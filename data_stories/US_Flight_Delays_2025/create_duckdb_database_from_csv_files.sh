duckdb flights.duckdb "CREATE TABLE flight_delays AS SELECT * FROM read_csv_auto('data/flight_delays_2025_*.csv');"
