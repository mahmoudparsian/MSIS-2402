**Yes, DuckDB can read directly from a `.zip` file without unzipping it first**, using its built-in spatial/archive extension (`spatial`) or standard globbing features.

Here is how you can query or create a table directly from CSV files inside a `.zip` archive:

### Method 1: Using the `spatial` extension (Standard Zip Files)

DuckDB uses the `zipfs` extension to handle generic `.zip` archives.

```sql
-- Load the extension (DuckDB will auto-install if needed)
INSTALL zipfs FROM community;
LOAD zipfs;
duckdb flights2.duckdb -c "
CREATE TABLE flight_delays AS
SELECT * FROM read_csv_auto('zip://flight_delays_2025.zip/*.csv');

-- Create table directly from CSV files inside the zip
CREATE TABLE flight_delays AS 
SELECT * 
FROM read_csv_auto('zip://flight_delays_2025.zip/*.csv');

```

If your zip contains subdirectories or specific 
file patterns, you can adjust the path inside 
the zip file string:

```sql
SELECT * FROM read_csv_auto('zip://flight_delays_2025.zip/flight_delays_2025_*.csv');

```

---

### Method 2: Python / CLI Example

If you are running this in Python with your `flights.duckdb` persistent database:

```python
import duckdb

con = duckdb.connect("flights.duckdb")

# Install and load the spatial extension for zip support
con.execute("INSTALL zipfs FROM community; LOAD zipfs;")

# Create table directly from the zipped CSVs
con.execute("""
    CREATE OR REPLACE TABLE flight_delays AS 
    SELECT * 
    FROM read_csv_auto('zip://flight_delays_2025.zip/*.csv');
""")

print("Successfully loaded table from zip archive!")
con.close()

```

---

### Note on Compression Types

* **`.zip` archives:** Requires `INSTALL zipfs FROM community; LOAD zipfs;` as shown above.
* **`.gz` files:** DuckDB natively supports `.gz` files **without any extensions**. 
If your 12 files are individually compressed as `flight_delays_2025_01.csv.gz`, 
you can read them directly without `spatial`:
```sql
CREATE TABLE flight_delays AS 
SELECT * FROM read_csv_auto('flight_delays_2025_*.csv.gz');

```

data: and the number of records

% cd data
% wc -l *
  539748 flight_delays_2025_01.csv
  504885 flight_delays_2025_02.csv
  600873 flight_delays_2025_03.csv
  583951 flight_delays_2025_04.csv
  605649 flight_delays_2025_05.csv
  611576 flight_delays_2025_06.csv
  631429 flight_delays_2025_07.csv
  602379 flight_delays_2025_08.csv
  562440 flight_delays_2025_09.csv
  605845 flight_delays_2025_10.csv
  570551 flight_delays_2025_11.csv
  582305 flight_delays_2025_12.csv
 7001631 total