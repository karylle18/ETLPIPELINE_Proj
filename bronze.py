import duckdb

duckdb.sql("""
    COPY (
        SELECT *
        FROM read_csv_auto('wfp_food_prices_phl.csv')
    )
    TO 'bronze.parquet'
    (FORMAT PARQUET)
""")

print(duckdb.sql("SELECT COUNT(*) AS bronze_rows FROM 'bronze.parquet'"))
