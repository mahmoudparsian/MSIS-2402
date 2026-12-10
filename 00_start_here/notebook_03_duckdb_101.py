import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium", sql_output="pandas")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import pandas as pd
    import matplotlib.pyplot as plt
    import tempfile
    from pathlib import Path
    return Path, duckdb, mo, pd, plt, tempfile


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 1 — DuckDB 101

    **MSIS-2402 — Database Management Systems: Fundamentals of SQL**

    DuckDB Basics for Analytics

    Topics:

    - What is DuckDB
    - Installation
    - Reading CSV files
    - Creating tables
    - Running SQL queries
    - DuckDB + Pandas
    - Multiple CSV files
    - DuckDB vs Spark / BigQuery
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 2 — What is DuckDB?

    DuckDB is an **in-process (embedded) analytical database**.

    Key idea:

    It runs **inside your application** (Python, R, a Marimo notebook) — there is
    no separate database server to install, configure, or connect to.

    Characteristics:

    - open-source
    - columnar, vector-execution engine
    - optimized for analytics (OLAP), not high-volume transaction processing
    - no server required — `import duckdb; con = duckdb.connect()` and you're
      querying
    - very fast on datasets from a few MB up to tens of GB, on a single laptop

    Think of DuckDB as: **"SQLite for analytics"**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 3 — Why Use DuckDB for Teaching?

    Advantages for students:

    - No database server setup (no install, no admin password, no port conflicts)
    - Works directly with CSV files — no separate load step required
    - Fast analytics queries, even on a laptop
    - Runs inside **Marimo notebooks** — the notebooks used throughout this course
    - Supports (most of) standard SQL, so the skills transfer to Postgres/MySQL/Snowflake

    Typical workflow:

    CSV → DuckDB → SQL → Pandas / Visualization
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 4 — DuckDB vs Traditional Databases

    | Feature                 | DuckDB       | MySQL / PostgreSQL |
    |--------------------------|--------------|---------------------|
    | Server required          | ❌ No        | ✔ Yes               |
    | Installation complexity  | Very easy (`pip install "duckdb>=2.0"`) | Medium (server install + config) |
    | Analytics (OLAP) performance | Excellent | Good |
    | Transactional (OLTP) performance | Not the design target | Excellent |
    | Runs embedded inside Python | ✔ Yes | ❌ No — connects to an external server process |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 5 — DuckDB vs Traditional Databases (cont.)

    DuckDB is designed for:

    **analytics, data science, and exploration** — not for high-concurrency
    transactional apps (that's what MySQL/Postgres are for).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 6 — Installing DuckDB

    Install using pip:

    ```bash
    python3 -m pip install "duckdb>=2.0"
    ```

    Verify installation:

    ```python
    import duckdb
    print(duckdb.__version__)   # 2.x.x
    ```

    Works on Mac, Windows, and Linux.

    Full step-by-step setup: the course's **`software_installation/`** guide.
    """)
    return


@app.cell
def _(duckdb):
    # ▶ Slide 6 — verify the installation
    # (the `pip install` line runs in a terminal, not in a notebook)
    print(duckdb.__version__)   # 2.x.x
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 7 — Using DuckDB in Python

    Example:

    ```python
    import duckdb

    con = duckdb.connect()   # in-memory database — nothing written to disk

    con.execute("SELECT 1 + 1").fetchall()
    ```

    Output:

    ```
    [(2,)]
    ```

    DuckDB executes **standard SQL queries**, right inside your Python process.
    """)
    return


@app.cell
def _(duckdb):
    # ▶ Slide 7 — `import duckdb` is in the first cell of this notebook
    con = duckdb.connect()   # in-memory database — nothing written to disk

    con.execute("SELECT 1 + 1").fetchall()
    return (con,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 8 — Reading a CSV File

    DuckDB can read CSV files directly — no `CREATE TABLE` or import step needed.
    First, let's create a small sample file so this example is fully
    **self-contained and runnable, top to bottom**:

    ```python
    import pandas as pd

    # A tiny sample with the same shape as the Week 1 "sales" dataset
    sample_sales = pd.DataFrame({
        "sale_id":          [1, 2, 3, 4, 5, 6],
        "sale_date":        ["2024-01-05", "2024-01-06", "2024-01-06",
                              "2024-01-07", "2024-01-08", "2024-01-08"],
        "product_id":       [101, 102, 101, 103, 102, 104],
        "product_category": ["Electronics", "Home", "Electronics",
                              "Office", "Home", "Electronics"],
        "quantity":         [2, 1, 3, 5, 2, 1],
        "unit_price":       [199.99, 49.50, 199.99, 12.75, 49.50, 899.00],
        "total_amount":     [399.98, 49.50, 599.97, 63.75, 99.00, 899.00],
    })
    sample_sales.to_csv("sales.csv", index=False)   # written to the folder you started from
    ```
    """)
    return


@app.cell
def _(pd):
    # ▶ Slide 8 — `import pandas as pd` is in the first cell of this notebook
    # A tiny sample with the same shape as the Week 1 "sales" dataset
    sample_sales = pd.DataFrame({
        "sale_id":          [1, 2, 3, 4, 5, 6],
        "sale_date":        ["2024-01-05", "2024-01-06", "2024-01-06",
                              "2024-01-07", "2024-01-08", "2024-01-08"],
        "product_id":       [101, 102, 101, 103, 102, 104],
        "product_category": ["Electronics", "Home", "Electronics",
                              "Office", "Home", "Electronics"],
        "quantity":         [2, 1, 3, 5, 2, 1],
        "unit_price":       [199.99, 49.50, 199.99, 12.75, 49.50, 899.00],
        "total_amount":     [399.98, 49.50, 599.97, 63.75, 99.00, 899.00],
    })
    sales_csv = "sales.csv"
    sample_sales.to_csv(sales_csv, index=False)   # written to the folder you started from
    sample_sales
    return sales_csv, sample_sales


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 9 — Reading a CSV File (cont.)

    Now query the file directly with SQL — in a Marimo SQL cell, or in Python
    with `con.sql("...")` on the `con` from Slide 7:

    ```sql
    SELECT *
    FROM read_csv_auto('sales.csv')
    LIMIT 5;
    ```

    DuckDB automatically:

    - detects column names (from the CSV header)
    - infers data types (dates, integers, decimals, text)
    """)
    return


@app.cell
def _(con, mo, sales_csv):
    _df = mo.sql(
        f"""
        -- ▶ Slide 9 — query the CSV file directly
        SELECT *
        FROM read_csv_auto('{sales_csv}')
        LIMIT 5;
        """,
        engine=con
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 10 — Creating a Table from CSV

    Convert CSV → table:

    ```sql
    CREATE OR REPLACE TABLE sales AS
    SELECT * FROM read_csv_auto('sales.csv');
    ```

    Now the table **sales** exists in this DuckDB connection — later queries
    can reference `sales` directly, without repeating `read_csv_auto(...)`.

    ```sql
    DESCRIBE sales;
    ```
    """)
    return


@app.cell
def _(con, mo, sales_csv):
    _df = mo.sql(
        f"""
        -- ▶ Slide 10 — convert CSV → table
        CREATE OR REPLACE TABLE sales AS
        SELECT * FROM read_csv_auto('{sales_csv}');
        """,
        engine=con
    )
    sales_table = "sales"   # Python cells below use this name
    return (sales_table,)


@app.cell
def _(con, mo, sales):
    _df = mo.sql(
        f"""
        -- ▶ Slide 10 — the columns and the types DuckDB inferred
        DESCRIBE sales;
        """,
        engine=con
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 11 — Query Example

    ```sql
    SELECT product_category,
           ROUND(SUM(total_amount), 2) AS revenue
    FROM sales
    GROUP BY product_category
    ORDER BY revenue DESC;
    ```

    Result on the 6-row sample: Electronics 1898.95 · Home 148.5 · Office 63.75

    Business question:

    Which product category generates the most revenue?
    """)
    return


@app.cell
def _(con, mo, sales):
    _df = mo.sql(
        f"""
        -- ▶ Slide 11 — revenue per product category
        SELECT product_category,
               ROUND(SUM(total_amount), 2) AS revenue
        FROM sales
        GROUP BY product_category
        ORDER BY revenue DESC;
        """,
        engine=con
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 12 — DuckDB + Pandas

    ```python
    # reuse the same `con` from Slide 8 — the `sales` table already exists there
    df = con.execute("\""
        SELECT *
        FROM sales
        ORDER BY total_amount DESC, sale_id
        LIMIT 10
    "\"").df()

    df
    ```

    DuckDB returns a **Pandas DataFrame** via `.df()` — Marimo shows it as a
    table, ready for `matplotlib` or anything else in the Python data stack.
    """)
    return


@app.cell
def _(con, sales_table):
    # ▶ Slide 12 — reuse the same `con` — the `sales` table (Slide 10) already exists there
    _df = con.execute(f"""
        SELECT *
        FROM {sales_table}
        ORDER BY total_amount DESC, sale_id
        LIMIT 10
    """).df()

    _df
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 13 — Visualization Example

    ```python
    import matplotlib.pyplot as plt

    # same `con`, same `sales` table as Slides 8–10
    df = con.execute("\""
        SELECT product_category,
               SUM(total_amount) AS revenue
        FROM sales
        GROUP BY product_category
        ORDER BY revenue DESC
    "\"").df()

    df.plot(kind="bar", x="product_category", y="revenue", legend=False)
    plt.ylabel("Revenue ($)")
    plt.title("Revenue by Product Category")
    plt.tight_layout()
    plt.show()
    ```
    """)
    return


@app.cell
def _(con, plt, sales_table):
    # ▶ Slide 13 — `import matplotlib.pyplot as plt` is in the first cell
    # same `con`, same `sales` table as Slides 8–10
    _df = con.execute(f"""
        SELECT product_category,
               SUM(total_amount) AS revenue
        FROM {sales_table}
        GROUP BY product_category
        ORDER BY revenue DESC
    """).df()

    _df.plot(kind="bar", x="product_category", y="revenue", legend=False)
    plt.ylabel("Revenue ($)")
    plt.title("Revenue by Product Category")
    plt.tight_layout()
    plt.gca()   # in Marimo, the last expression shows the chart (instead of plt.show())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 14 — Visualization Example (cont.)

    Workflow:

    SQL → Pandas → Visualization
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 15 — Reading Multiple CSV Files

    If your data is split across several files (e.g. `sales_jan.csv`,
    `sales_feb.csv`, `sales_mar.csv` in a `data/` folder — an example, these files
    are not in the course repo), DuckDB can read them all at once with a
    glob pattern:

    ```sql
    SELECT *
    FROM read_csv_auto('data/sales_*.csv');
    ```

    DuckDB loads and stacks all matching files into one result — the files
    must have the same columns.

    Useful for:

    - partitioned datasets (one file per day/month)
    - large data collections split across many files
    """)
    return


@app.cell
def _(Path, sample_sales, tempfile):
    # ▶ Slide 15 — make three small monthly files so the glob example runs.
    # They go to a temporary folder (not into the course folder).
    data_folder = Path(tempfile.gettempdir()) / "msis2402_duckdb101_data"
    data_folder.mkdir(exist_ok=True)
    for _i, _month in enumerate(["jan", "feb", "mar"]):
        _part = sample_sales.iloc[2 * _i : 2 * _i + 2].copy()   # 2 rows per month
        _part["sale_date"] = _part["sale_date"].str.replace("2024-01", f"2024-0{_i + 1}")
        _part.to_csv(data_folder / f"sales_{_month}.csv", index=False)
    sorted(_p.name for _p in data_folder.glob("sales_*.csv"))
    return (data_folder,)


@app.cell
def _(con, data_folder, mo):
    _df = mo.sql(
        f"""
        -- ▶ Slide 15 — read all matching files at once
        SELECT *
        FROM read_csv_auto('{data_folder}/sales_*.csv');
        """,
        engine=con
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 16 — DuckDB vs Spark vs BigQuery

    | System    | Best Use Case                        |
    |-----------|----------------------------------------|
    | DuckDB    | Local analytics (single machine)       |
    | Spark     | Distributed big data processing (cluster) |
    | BigQuery  | Cloud data warehouse analytics         |
    | Snowflake | Cloud data warehouse analytics         |

    Rule of thumb:

    ```
    DuckDB   → laptop
    Spark    → cluster
    BigQuery / Snowflake → cloud
    ```
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 17 — DuckDB in 30 Seconds

    Complete workflow example — CSV to chart, in one script:

    ```python
    import duckdb
    import matplotlib.pyplot as plt

    con = duckdb.connect()

    df = con.execute("\""
        SELECT product_category,
               SUM(total_amount) AS revenue
        FROM read_csv_auto('sales.csv')
        GROUP BY product_category
        ORDER BY revenue DESC
    "\"").df()

    df.plot(kind="bar", x="product_category", y="revenue", legend=False)
    plt.show()
    ```
    """)
    return


@app.cell
def _(duckdb, plt, sales_csv):
    # ▶ Slide 17 — the whole script in one cell (imports are in the first cell);
    # its own new connection `_con`, reading the CSV file from Slide 8
    _con = duckdb.connect()

    _df = _con.execute(f"""
        SELECT product_category,
               SUM(total_amount) AS revenue
        FROM read_csv_auto('{sales_csv}')
        GROUP BY product_category
        ORDER BY revenue DESC
    """).df()

    _df.plot(kind="bar", x="product_category", y="revenue", legend=False)
    plt.gca()   # in Marimo, the last expression shows the chart (instead of plt.show())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 18 — DuckDB in 30 Seconds (cont.)

    Pipeline:

    CSV → DuckDB → SQL → Pandas → Visualization
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 19 — Summary-1

    DuckDB is:

    - lightweight
    - fast
    - easy to install (`pip install "duckdb>=2.0"`, no server)
    - ideal for analytics on CSV/Parquet data

    Typical workflow:

    CSV → DuckDB → SQL → Python Visualization
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Slide 20 — Summary-2

    We will use DuckDB throughout this course to:

    - explore datasets
    - run SQL analytics
    - visualize results
    """)
    return


if __name__ == "__main__":
    app.run()
