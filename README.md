# Philippines Food Prices: ETL Pipeline and Dashboard

This is our final project for ADBMS. We took raw food price data from the Philippines, cleaned it step by step, and made a dashboard so anyone can explore how prices changed over the years.

## About the data

We used the WFP Philippines Food Prices dataset (about 247,000 rows). It has prices of rice, fish, meat, vegetables and more from markets all over the country, from the year 2000 up to October 2026.

**Dataset Source:** https://data.humdata.org/dataset/wfp-food-prices-for-philippines

## How the pipeline works

We followed the bronze, silver and gold steps:

- **Bronze** (`bronze.py`): the raw CSV saved as it is into a parquet file.
- **Silver** (`silver.py`): the cleaned version. We kept only prices per kilo, removed odd rows and extreme prices, fixed region names, and grouped similar items together (for example, all kinds of rice are now just "Rice").
- **Gold** (`gold.py`): small summary tables ready for the dashboard, such as the average price per month, per year and per region.
- **Dashboard** (`app.py`): a Streamlit page that reads the gold tables using DuckDB queries.

## How to run it

1. Put all the files in one folder, together with the dataset. 
2. Install what we need:
   ```
   pip install -r requirements.txt
   ```
3. Run the files in this order:
   ```
   python bronze.py
   python silver.py
   python gold.py
   streamlit run app.py
   ```

## Who did what

| Member | Work |
|---|---|
| Karylle Lynn Dellosa | Finding the dataset, setting up the GitHub repo, `bronze.py` |
| Carmel Mariane Hayag | `requirements.txt`, `silver.py` |
| Armisty | `gold.py`, `app.py` |
