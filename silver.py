import duckdb

duckdb.sql("""
    COPY (
        WITH cleaned AS (
            SELECT
                date AS price_date,
                YEAR(date) AS year,
                MONTH(date) AS month,
                STRFTIME(date, '%Y-%m') AS year_month,
                REPLACE(admin1, ' region', ' Region') AS region,
                admin2 AS province,
                market,
                category,
                commodity,
                CASE
                    WHEN commodity LIKE 'Rice%' THEN 'Rice'
                    WHEN commodity LIKE 'Fish%' THEN 'Fish'
                    WHEN commodity LIKE 'Meat (pork%' THEN 'Pork'
                    WHEN commodity LIKE 'Meat (beef%' THEN 'Beef'
                    WHEN commodity LIKE 'Meat (chicken%' THEN 'Chicken'
                    WHEN commodity = 'Chicken' THEN 'Chicken'
                    WHEN commodity LIKE 'Garlic%' THEN 'Garlic'
                    WHEN commodity LIKE 'Onions%' THEN 'Onions'
                    WHEN commodity LIKE 'Cabbage%' THEN 'Cabbage'
                    WHEN commodity LIKE 'Bananas%' THEN 'Bananas'
                    WHEN commodity LIKE 'Mangoes%' THEN 'Mangoes'
                    WHEN commodity LIKE 'Maize (%' THEN 'Maize'
                    WHEN commodity LIKE 'Sugar%' THEN 'Sugar'
                    WHEN commodity LIKE 'Beans%' THEN 'Beans'
                    WHEN commodity LIKE 'Groundnuts%' THEN 'Groundnuts'
                    WHEN commodity LIKE 'Shrimp%' THEN 'Shrimp'
                    ELSE commodity
                END AS commodity_family,
                pricetype,
                price AS price_php,
                usdprice AS price_usd
            FROM 'bronze.parquet'
            WHERE unit = 'KG'
              AND priceflag <> 'aggregate'
              AND commodity <> 'Rice (paddy)'
        ),
        medians AS (
            SELECT
                commodity,
                pricetype,
                MEDIAN(price_php) AS median_price
            FROM cleaned
            GROUP BY commodity, pricetype
        )
        SELECT cleaned.*
        FROM cleaned
        JOIN medians
            ON cleaned.commodity = medians.commodity
            AND cleaned.pricetype = medians.pricetype
        WHERE cleaned.price_php >= medians.median_price / 4
          AND cleaned.price_php <= medians.median_price * 4
    )
    TO 'silver.parquet'
    (FORMAT PARQUET)
""")

print(duckdb.sql("SELECT COUNT(*) AS silver_rows FROM 'silver.parquet'"))
print(duckdb.sql("SELECT * FROM 'silver.parquet' LIMIT 5"))
