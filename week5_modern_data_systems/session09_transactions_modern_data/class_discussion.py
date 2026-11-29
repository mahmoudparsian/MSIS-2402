# MSIS-2402 Class Discussion (the session's warm-up before the lab). Run: marimo edit class_discussion.py
import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import os
    import tempfile
    from pathlib import Path
    return (Path, duckdb, os, tempfile, mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Week 5: Class Discussion 1 (Transactions and Modern Data Systems)

    **MSIS-2402 · Session 9** · work in pairs, just before the lab · **not graded, nothing to submit**

    `orders`, `order_items`, `payments`, `shipments` (copied into `data/oltp_database/`). Work in DuckDB; item 5 also uses MySQL (the `isba_shop` database you loaded in Week 4).

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `START TRANSACTION` / `COMMIT` / `ROLLBACK` | Group statements so they all happen, or none do |
    | `CHECK` constraint | A rule every row must satisfy, e.g. `stock >= 0` |
    | `COUNT(DISTINCT ...)` | Count unique values, e.g. orders that have a payment |
    | CTE + `JOIN` to reconcile | Total one table per key, then compare it with another table |
    | `COPY ... TO ... (FORMAT parquet)` | Export a table to a columnar file |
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
    ## 1. (Discussion) Power loss in the middle of a checkout

    A checkout writes four things: one row in `orders`, several rows in `order_items`, one in
    `payments`, and one in `shipments`. The server loses power after the `order_items` rows are
    written but before the payment is.

    > 💬 **Discuss:** When the server restarts, what should the database contain for this order?
    > Which letter of **ACID** promises that?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) One payment and one shipment per order?

    In one query (scalar subqueries), return one row with: `n_orders`, `n_payments`,
    `n_shipments` (row counts), `n_paid_orders` (distinct `order_id`s in `payments`), and
    `n_shipped_orders` (distinct `order_id`s in `shipments`).
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
        -- one row: n_orders, n_payments, n_shipments, n_paid_orders, n_shipped_orders
        SELECT *
        FROM payments
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Does every order have exactly one payment and exactly one shipment?
    """)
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
    ## 3. (SQL + Discussion) Does the money add up?

    For each order, compare its `payment_amount` with the total `sales_amount` of its line items:

    | Spec | |
    |---|---|
    | CTE `item_totals` | one row per `order_id`: `items_total` = `SUM(sales_amount)` from `order_items` |
    | Join | `payments p` to `item_totals t` on `order_id` |
    | Columns (one row) | `orders_compared` (`COUNT(*)`), `exact_matches` (orders where `ROUND(p.payment_amount, 2) = ROUND(t.items_total, 2)`), `avg_payment` and `avg_items_total` (each rounded to 2 decimals) |
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        SELECT *
        FROM payments
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** How many orders match to the cent? How do the two averages compare? This dataset was generated one table at a time, so nothing tied the tables together. In a real shop, what would make the payment and the line items agree, and is "wrap it in a transaction" the whole answer?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (Discussion) The last Watch

    The shop has one Watch left. Two staff members process two orders for it at almost the same
    moment. Each one runs *read the stock → it's 1, so OK to sell → set the stock to 0*.

    > 💬 **Discuss:** Draw the timeline, step by step, for both people. How many Watches were
    > sold, and how many existed? What would the database have to do to stop this? (Today's
    > Session 9 Lab B reproduces this with two live MySQL sessions.)

    | Time | Staff member A | Staff member B | Stock in the table |
    |---|---|---|---|
    | t1 | | | 1 |
    | t2 | | | |
    | t3 | | | |
    | t4 | | | |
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
    ## 5. (SQL + Discussion: debug it) A failed `UPDATE` inside a transaction

    Run this script **line by line**, first in DuckDB, then in MySQL (at the `mysql>` prompt,
    after `CREATE DATABASE scratch; USE scratch;`):

    ```sql
    CREATE TABLE inventory (
        product_id INT PRIMARY KEY,
        stock      INT NOT NULL CHECK (stock >= 0)
    );
    INSERT INTO inventory VALUES (1, 10), (2, 3);

    START TRANSACTION;
    UPDATE inventory SET stock = stock - 1 WHERE product_id = 1;
    UPDATE inventory SET stock = stock - 5 WHERE product_id = 2;   -- fails
    COMMIT;

    SELECT * FROM inventory ORDER BY product_id;
    ```

    **Predict first:** after the failed `UPDATE` and the `COMMIT`, what is product 1's stock?
    The button runs the DuckDB half, one statement at a time, on a fresh scratch database (not
    the shop tables) and shows what each statement did. Do the MySQL half yourself.
    """)
    return


@app.cell
def _(mo):
    txn_button = mo.ui.run_button(label="Run the script in DuckDB, line by line")
    txn_button
    return (txn_button,)


@app.cell
def _(duckdb, mo, txn_button):
    mo.stop(not txn_button.value, mo.md("*Write down your prediction, then click the button.*"))
    _script = [
        "CREATE TABLE inventory (product_id INT PRIMARY KEY, stock INT NOT NULL CHECK (stock >= 0))",
        "INSERT INTO inventory VALUES (1, 10), (2, 3)",
        "START TRANSACTION",
        "UPDATE inventory SET stock = stock - 1 WHERE product_id = 1",
        "UPDATE inventory SET stock = stock - 5 WHERE product_id = 2",
        "COMMIT",
        "SELECT * FROM inventory ORDER BY product_id",
    ]
    _scratch = duckdb.connect()  # a separate, empty in-memory database
    _log = []
    for _stmt in _script:
        try:
            _rows = _scratch.execute(_stmt).fetchall()
            _log.append({"statement": _stmt, "outcome": "ok: " + str(_rows)})
        except duckdb.Error as _e:
            _log.append({"statement": _stmt, "outcome": "ERROR: " + str(_e).splitlines()[0]})
    _scratch.close()
    mo.ui.table(_log, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Compare the final stock for product 1 in DuckDB and in MySQL. Which system kept the first `UPDATE`, and which threw it away? If your application's code ignored the error and carried on to `COMMIT`, what would happen in each system? What should the code do instead?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (SQL + Discussion) Row file vs. column file

    The sheet saves `order_items` in a **columnar** format with
    `COPY order_items TO 'order_items.parquet' (FORMAT parquet);`, compares its size with the CSV
    (Mac: `ls -l`; Windows: `dir`), then looks inside the Parquet file:

    ```sql
    SELECT path_in_schema AS column_name,
           SUM(total_compressed_size) AS bytes
    FROM parquet_metadata('order_items.parquet')
    GROUP BY column_name
    ORDER BY bytes DESC;
    ```

    By hand (DuckDB command line, in this folder): run the `COPY`, compare the two file sizes
    with `ls -l order_items.parquet data/oltp_database/order_items.csv` (Mac) or
    `dir order_items.parquet data\oltp_database\order_items.csv` (Windows), run the query above,
    and delete the `.parquet` file afterwards.

    Or click the button: it does the same, writing the Parquet file to a temporary folder that is
    deleted afterwards (so nothing is left in this folder).
    """)
    return


@app.cell
def _(mo):
    parquet_button = mo.ui.run_button(label="Write order_items.parquet and compare")
    parquet_button
    return (parquet_button,)


@app.cell
def _(TABLES, con, mo, os, parquet_button, tempfile):
    mo.stop(not parquet_button.value, mo.md("*Click the button to write the Parquet file.*"))
    with tempfile.TemporaryDirectory() as _tmp:
        _pq = f"{_tmp}/order_items.parquet"
        con.execute(f"COPY order_items TO '{_pq}' (FORMAT parquet)")
        _csv_bytes = os.path.getsize(TABLES["order_items"])
        _pq_bytes = os.path.getsize(_pq)
        _cols = con.execute(f"""
            SELECT path_in_schema AS column_name,
                   SUM(total_compressed_size) AS bytes
            FROM parquet_metadata('{_pq}')
            GROUP BY column_name
            ORDER BY bytes DESC
        """).df()
    mo.vstack([
        mo.md(f"| File | Bytes |\n|---|---:|\n| `{TABLES['order_items']}` | {_csv_bytes:,} |\n"
              f"| `order_items.parquet` | {_pq_bytes:,} |"),
        mo.md("**Bytes per column inside the Parquet file:**"),
        mo.ui.table(_cols, selection=None),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** A "revenue by category" query needs only two columns. Roughly what share of the Parquet file does it need to read? Why do data warehouses (Snowflake, BigQuery, Redshift) store data by column, while MySQL stores it by row? Which kind of system would you pick for (a) the checkout, (b) a 5-year sales dashboard?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] say which ACID letter covers a half-finished checkout
    - [ ] reconcile two tables with a CTE and a `JOIN`
    - [ ] draw the lost-update timeline and say how a database prevents it
    - [ ] explain what DuckDB and MySQL do after a failed statement in a transaction
    - [ ] explain why analytics systems store data by column

    Next: **Session 9 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
