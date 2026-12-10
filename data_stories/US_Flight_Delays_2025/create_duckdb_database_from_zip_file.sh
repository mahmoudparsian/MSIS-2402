duckdb flights.duckdb -c "
INSTALL zipfs FROM community;
LOAD zipfs;
CREATE TABLE flight_delays AS
SELECT * FROM read_csv_auto('zip://data_as_zip/flight_delays_2025.zip/*.csv');
"
