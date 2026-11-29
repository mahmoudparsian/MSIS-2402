# MSIS-2402 Class Discussion (the session's warm-up before the lab). Run: marimo edit class_discussion.py
import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    return (Path, duckdb, subprocess, sys, tempfile, mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Week 4: Class Discussion 1 (Client–Server Databases)

    **MSIS-2402 · Session 7** · work in pairs, just before the lab · **not graded, nothing to submit**

    All seven OLTP tables (copied into `data/oltp_database/`). Work in DuckDB here; today's lab loads the same data into MySQL.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `UNION ALL` | Stack the results of several queries into one result |
    | `NOT EXISTS` | Find rows with no matching row in another table (orphans) |
    | `FOREIGN KEY` constraint | A rule the server enforces: a row can't point to a missing parent |
    | `EXTRACT(YEAR FROM ...)` | Pull one part (year, month, …) out of a date |
    | `GROUP BY ALL` vs. `GROUP BY col` | DuckDB-only shortcut vs. the portable form MySQL also accepts |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How to use this notebook

    1. Open a terminal **in this folder** (the one with this notebook and `data/`) and run
       `marimo edit class_discussion.py`. The data paths are relative to this folder.
    2. The cell below loads the tables into an in-memory DuckDB database. The same
       statements work in the DuckDB command line (`duckdb`):

    ```sql
    CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('data/oltp_database/customers.csv');
    CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('data/oltp_database/stores.csv');
    CREATE OR REPLACE TABLE products AS SELECT * FROM read_csv_auto('data/oltp_database/products.csv');
    CREATE OR REPLACE TABLE orders AS SELECT * FROM read_csv_auto('data/oltp_database/orders.csv');
    CREATE OR REPLACE TABLE order_items AS SELECT * FROM read_csv_auto('data/oltp_database/order_items.csv');
    CREATE OR REPLACE TABLE payments AS SELECT * FROM read_csv_auto('data/oltp_database/payments.csv');
    CREATE OR REPLACE TABLE shipments AS SELECT * FROM read_csv_auto('data/oltp_database/shipments.csv');
    ```

    3. Work through the items with your partner. Items marked **(Discussion)** have no SQL:
       be ready to explain your reasoning out loud. Each **(SQL)** item has a starter cell
       that only previews a table: replace its query with yours and run it (Ctrl/Cmd + Enter).
    """)
    return


@app.cell
def _(Path, duckdb, mo):
    TABLES = {
        "customers": "data/oltp_database/customers.csv",
        "stores": "data/oltp_database/stores.csv",
        "products": "data/oltp_database/products.csv",
        "orders": "data/oltp_database/orders.csv",
        "order_items": "data/oltp_database/order_items.csv",
        "payments": "data/oltp_database/payments.csv",
        "shipments": "data/oltp_database/shipments.csv",
    }
    _missing = [p for p in TABLES.values() if not Path(p).exists()]
    mo.stop(
        bool(_missing),
        mo.callout(mo.md(
            "**Data not found:** " + ", ".join(f"`{p}`" for p in _missing)
            + ". Start Marimo **in this notebook's folder** (the one with `data/`)."
        ), kind="danger"),
    )
    con = duckdb.connect()
    for _name, _path in TABLES.items():
        con.execute(f"CREATE OR REPLACE TABLE {_name} AS SELECT * FROM read_csv_auto('{_path}')")
    return (TABLES, con,)


@app.cell
def _(TABLES, con, mo):
    n = {}
    _lines = ["| Table | Rows | Columns |", "|---|---:|---|"]
    for _name in TABLES:
        n[_name] = con.execute(f"SELECT COUNT(*) FROM {_name}").fetchall()[0][0]
        _cols = ", ".join(f"`{r[0]}`" for r in con.execute(f"DESCRIBE {_name}").fetchall())
        _lines.append(f"| `{_name}` | {n[_name]:,} | {_cols} |")
    mo.vstack([
        mo.md("## The data, loaded\n\n" + "\n".join(_lines) + "\n\nFirst 5 rows of each table:"),
        mo.ui.tabs({_t: mo.ui.table(con.execute(f"SELECT * FROM {_t} LIMIT 5").df(), selection=None) for _t in TABLES}),
    ])
    return (n,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    # Simple
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. (Discussion) What does a server do?

    All quarter, DuckDB has run *inside* your own Python/Marimo process, reading files on your
    laptop. A real online shop has a website, a warehouse app, and 40 analysts all using the
    same data at the same time.

    > 💬 **Discuss:** Name three jobs a database **server** (like MySQL) has to do that
    > DuckDB-in-your-notebook never had to.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Row counts of all seven tables, in one query

    Write **one** query (hint: `UNION ALL`) that returns the row count of all seven tables:
    columns `table_name` (the table's name, typed as text) and `n_rows`, one row per table, in
    this order: `customers`, `stores`, `products`, `orders`, `order_items`, `payments`,
    `shipments`.

    Keep the numbers: in today's lab you'll load the same data into MySQL, and these counts are
    how you'll know the load worked.
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
        -- columns: table_name, n_rows (one row per table, in the order above)
        SELECT *
        FROM customers
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    # Intermediate
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. (SQL + Discussion) Orphans: who keeps the data honest?

    The CSV files carry no rules: nothing stops a row in `orders` from pointing to a
    `customer_id` that doesn't exist. Using `NOT EXISTS` (or `LEFT JOIN ... IS NULL`), write
    **one** query that returns one row with four counts: `orders_missing_customer`,
    `orders_missing_store`, `items_missing_order` (`order_items` rows whose order doesn't exist),
    and `items_missing_product`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        -- one row, four columns: orders_missing_customer, orders_missing_store, items_missing_order, items_missing_product
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** What do you find? If a web app with no checks had been typing this data in for a year, would you expect the same answer? Who should be responsible for keeping it true: the application, or the database?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (Discussion: try it) Two processes, one DuckDB file

    The discussion sheet asks you to open two terminal windows and start `python3` in each:

    ```python
    # Window 1: create a database file and keep the connection open
    import duckdb
    con = duckdb.connect('shop.duckdb')
    con.execute("CREATE TABLE t AS SELECT 42 AS x")
    ```

    ```python
    # Window 2: try to read the same file
    import duckdb
    duckdb.connect('shop.duckdb', read_only=True)
    ```

    **Guess first:** what happens in Window 2, even though it only wants to *read*?

    You can do it in two terminals (close Window 1 and delete `shop.duckdb` afterwards), or click
    the button: this notebook plays Window 1, a separate Python process plays Window 2, and the
    file lives in a temporary folder that is deleted afterwards.
    """)
    return


@app.cell
def _(mo):
    lock_button = mo.ui.run_button(label="Run the two-window experiment")
    lock_button
    return (lock_button,)


@app.cell
def _(duckdb, lock_button, mo, subprocess, sys, tempfile):
    mo.stop(not lock_button.value, mo.md("*Make your guess, then click the button above.*"))
    with tempfile.TemporaryDirectory() as _tmp:
        _db = f"{_tmp}/shop.duckdb"
        _window1 = duckdb.connect(_db)  # Window 1 keeps this connection open
        _window1.execute("CREATE TABLE t AS SELECT 42 AS x")
        _window2 = subprocess.run(
            [sys.executable, "-c", f"import duckdb; duckdb.connect({_db!r}, read_only=True); print('opened')"],
            capture_output=True, text=True,
        )
        _window1.close()
    _said = (_window2.stdout + _window2.stderr).strip().splitlines()
    mo.md("**Window 2 printed (last line):**\n\n```text\n" + (_said[-1] if _said else "(nothing)") + "\n```")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** What does that tell you about using a DuckDB file as the database behind a website that many people use at once?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    # Intermediate+
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. (SQL + Discussion: debug it) DuckDB-only SQL

    This query works in DuckDB; MySQL rejects this exact query with a syntax error. Run it and
    note the yearly counts:
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT EXTRACT(YEAR FROM order_date) AS yr,
               COUNT(*) AS n_orders
        FROM orders
        GROUP BY ALL
        ORDER BY yr;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Which part is DuckDB-only, and how would you rewrite it so the same query runs
    > on both? Name two other DuckDB features you've used this quarter that you would *not* expect
    > to work in MySQL.
    """)
    return


@app.cell
def _(con, mo):
    # Item 5 (portable): your turn
    _df = mo.sql(
        f"""
        -- Item 5 (portable): replace this preview with your query, then run the cell.
        -- your version that runs on DuckDB and MySQL
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo, n):
    mo.md(f"""
    ## 6. (Discussion) A report and a checkout at the same moment

    Two people use the shop's database at the same moment. An analyst starts a long revenue
    report over all {n['order_items']:,} `order_items`; halfway through, a customer's checkout adds
    3 new `order_items` rows and a payment.

    > 💬 **Discuss:** Should the analyst's report include the new rows? What would go wrong if it
    > included *some* of them (say, the line items but not the payment)? What does that tell you
    > the server has to do when many users read and write at the same time?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] count rows of several tables in one `UNION ALL` query
    - [ ] find orphan rows with `NOT EXISTS`
    - [ ] explain why one DuckDB file can't serve many writers at once
    - [ ] spot DuckDB-only SQL (`GROUP BY ALL`) and write the portable form

    Next: **Session 7 Lab A (MySQL)**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
