import duckdb

duckdb.sql("""
    COPY (
        SELECT
            year_month,
            commodity_family,
            ROUND(AVG(price_php), 2) AS avg_price,
            COUNT(DISTINCT market) AS num_markets
        FROM 'silver.parquet'
        WHERE pricetype = 'Retail'
        GROUP BY year_month, commodity_family
        ORDER BY year_month, commodity_family
    )
    TO 'gold_monthly.parquet'
    (FORMAT PARQUET)
""")

duckdb.sql("""
    COPY (
        WITH yearly AS (
            SELECT
                year,
                commodity_family,
                AVG(price_php) AS avg_price,
                COUNT(DISTINCT market) AS num_markets
            FROM 'silver.parquet'
            WHERE pricetype = 'Retail'
            GROUP BY year, commodity_family
        )
        SELECT
            year,
            commodity_family,
            ROUND(avg_price, 2) AS avg_price,
            num_markets,
            ROUND(
                (avg_price - LAG(avg_price) OVER (PARTITION BY commodity_family ORDER BY year))
                / LAG(avg_price) OVER (PARTITION BY commodity_family ORDER BY year) * 100,
                2
            ) AS yoy_pct
        FROM yearly
        ORDER BY commodity_family, year
    )
    TO 'gold_yearly.parquet'
    (FORMAT PARQUET)
""")

duckdb.sql("""
    COPY (
        SELECT
            year,
            region,
            commodity_family,
            ROUND(AVG(price_php), 2) AS avg_price,
            COUNT(DISTINCT market) AS num_markets
        FROM 'silver.parquet'
        WHERE pricetype = 'Retail'
        GROUP BY year, region, commodity_family
        ORDER BY year, region, commodity_family
    )
    TO 'gold_region.parquet'
    (FORMAT PARQUET)
""")

print(duckdb.sql("SELECT COUNT(*) AS gold_monthly_rows FROM 'gold_monthly.parquet'"))
print(duckdb.sql("SELECT COUNT(*) AS gold_yearly_rows FROM 'gold_yearly.parquet'"))
print(duckdb.sql("SELECT COUNT(*) AS gold_region_rows FROM 'gold_region.parquet'"))
print(duckdb.sql("SELECT * FROM 'gold_yearly.parquet' WHERE commodity_family = 'Rice' ORDER BY year"))