import duckdb
import streamlit as st

st.set_page_config(page_title="Philippines Food Prices", layout="wide")

st.title("Philippines Food Prices Dashboard")
st.write("Retail prices per kg in pesos, from the WFP Philippines food prices data (2000 to 2026).")

con = duckdb.connect()

family_rows = con.execute(
    "SELECT DISTINCT commodity_family FROM 'gold_yearly.parquet' ORDER BY commodity_family"
).fetchall()
families = [row[0] for row in family_rows]

year_rows = con.execute(
    "SELECT DISTINCT year FROM 'gold_yearly.parquet' ORDER BY year DESC"
).fetchall()
years = [row[0] for row in year_rows]

st.sidebar.header("Filters")
family = st.sidebar.selectbox("Commodity", families, index=families.index("Rice"))
year = st.sidebar.selectbox("Year", years, index=1)
st.sidebar.write("Note: 2026 only has data from January to October.")

latest = con.execute(
    "SELECT avg_price, yoy_pct, num_markets FROM 'gold_yearly.parquet' WHERE commodity_family = ? AND year = ?",
    [family, year],
).fetchone()

if latest is None:
    st.warning("No data for this commodity in this year. Please pick another one.")
    st.stop()

if latest[1] is None:
    change_text = "n/a"
else:
    change_text = str(latest[1]) + "%"

col1, col2, col3 = st.columns(3)
col1.metric("Average price per kg (PHP)", latest[0])
col2.metric("Change vs previous year", change_text)
col3.metric("Markets reporting", latest[2])

st.subheader("Monthly average price of " + family)
monthly_rows = con.execute(
    "SELECT year_month, avg_price FROM 'gold_monthly.parquet' WHERE commodity_family = ? ORDER BY year_month",
    [family],
).fetchall()
monthly_data = {
    "month": [row[0] for row in monthly_rows],
    "avg_price": [row[1] for row in monthly_rows],
}
st.line_chart(monthly_data, x="month", y="avg_price")

left, right = st.columns(2)

with left:
    st.subheader("Yearly average price of " + family)
    yearly_rows = con.execute(
        "SELECT year, avg_price FROM 'gold_yearly.parquet' WHERE commodity_family = ? ORDER BY year",
        [family],
    ).fetchall()
    yearly_data = {
        "year": [str(row[0]) for row in yearly_rows],
        "avg_price": [row[1] for row in yearly_rows],
    }
    st.bar_chart(yearly_data, x="year", y="avg_price")

with right:
    st.subheader("Year-over-year change (%) of " + family)
    change_rows = con.execute(
        "SELECT year, yoy_pct FROM 'gold_yearly.parquet' WHERE commodity_family = ? AND yoy_pct IS NOT NULL ORDER BY year",
        [family],
    ).fetchall()
    change_data = {
        "year": [str(row[0]) for row in change_rows],
        "yoy_pct": [row[1] for row in change_rows],
    }
    st.bar_chart(change_data, x="year", y="yoy_pct")

left, right = st.columns(2)

with left:
    st.subheader("Average price of " + family + " by region in " + str(year))
    region_rows = con.execute(
        "SELECT region, avg_price FROM 'gold_region.parquet' WHERE commodity_family = ? AND year = ? ORDER BY avg_price DESC",
        [family, year],
    ).fetchall()
    region_data = {
        "region": [row[0] for row in region_rows],
        "avg_price": [row[1] for row in region_rows],
    }
    st.bar_chart(region_data, x="region", y="avg_price")

with right:
    st.subheader("10 most expensive commodities in " + str(year))
    top_rows = con.execute(
        "SELECT commodity_family, avg_price FROM 'gold_yearly.parquet' WHERE year = ? ORDER BY avg_price DESC LIMIT 10",
        [year],
    ).fetchall()
    top_data = {
        "commodity": [row[0] for row in top_rows],
        "avg_price": [row[1] for row in top_rows],
    }
    st.bar_chart(top_data, x="commodity", y="avg_price")

st.subheader("Yearly table for " + family)
table_rows = con.execute(
    "SELECT year, avg_price, yoy_pct, num_markets FROM 'gold_yearly.parquet' WHERE commodity_family = ? ORDER BY year DESC",
    [family],
).fetchall()
table_data = {
    "Year": [str(row[0]) for row in table_rows],
    "Average price (PHP)": [row[1] for row in table_rows],
    "Change vs previous year (%)": [row[2] for row in table_rows],
    "Markets reporting": [row[3] for row in table_rows],
}
st.dataframe(table_data)

st.caption("The number of markets in the data grows over the years (7 before 2008, 17 until 2019, about 83 after 2020), so older averages come from fewer markets.")