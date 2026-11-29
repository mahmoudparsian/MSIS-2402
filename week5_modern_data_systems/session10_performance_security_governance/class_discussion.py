# MSIS-2402 Class Discussion (the session's warm-up before the lab). Run: marimo edit class_discussion.py
import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    from pathlib import Path
    return (Path, duckdb, mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Week 5: Class Discussion 2 (Performance, Security, and Governance)

    **MSIS-2402 · Session 10** · work in pairs, just before the lab · **not graded, nothing to submit**

    `customers`, `stores`, `orders`, `order_items`, `payments`, `shipments` (copied into `data/oltp_database/`). Work in DuckDB.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `COUNT(*) FILTER (WHERE ...)` | Measure how many rows a condition matches (its selectivity) |
    | Index | A sorted lookup structure that lets the database skip rows that can't match |
    | `HAVING COUNT(*) < 5` | Find small groups: a privacy check on group counts |
    | `CREATE VIEW` + `GRANT` | Give a user a limited, pre-shaped slice of the data |
    | `DELETE ... WHERE` | Remove rows: preview the same `WHERE` with `SELECT COUNT(*)` first |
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
    ## 1. (Discussion) Who may do what?

    The shop's database has three kinds of users: the **web application**, a **marketing
    analyst**, and the **database administrator** (DBA).

    > 💬 **Discuss:** For each one, which of these should it be allowed to do: read data, insert
    > rows, update rows, delete rows, create or drop tables? Why not simply give all three the
    > `root` password?

    | Permission | Web app | Marketing analyst | DBA |
    |---|:-:|:-:|:-:|
    | read data | | | |
    | insert rows | | | |
    | update rows | | | |
    | delete rows | | | |
    | create / drop tables | | | |
    """)
    return


@app.cell(hide_code=True)
def _(mo, n):
    mo.md(f"""
    ## 2. (SQL) How many rows does each condition match?

    In one query (`COUNT(*) FILTER (WHERE ...)`), count how many `orders` match each condition.
    One row, these columns:

    - `customer_42`: `customer_id = 42`
    - `store_7`: `store_id = 7`
    - `one_day`: `order_date = DATE '2023-03-03'`
    - `since_2021`: `order_date >= DATE '2021-01-01'`

    Then turn each count into a percentage of all {n['orders']:,} orders
    (count ÷ {n['orders']:,} × 100).
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
        -- one row: customer_42, store_7, one_day, since_2021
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
    ---
    # Intermediate
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. (Discussion) When does an index help?

    An **index** lets the database jump straight to the matching rows instead of reading the
    whole table.

    > 💬 **Discuss:** Using your numbers from item 2: for which of the four conditions would an
    > index help the most, and for which would it not help at all? In MySQL, `orders` already has
    > indexes on `customer_id` and `store_id`, even though nobody ran `CREATE INDEX`. Where did
    > they come from?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (SQL + Discussion) Anonymous… or not?

    A report shows how many customers fall in each **country × segment × gender** group. The
    `customers` table has no names or emails, so it looks anonymous. Find the groups with fewer
    than 5 customers:
    """)
    return


@app.cell
def _(con, mo):
    # Item 4: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT country, segment, gender, COUNT(*) AS n_customers
        FROM customers
        GROUP BY country, segment, gender
        HAVING COUNT(*) < 5
        ORDER BY n_customers, country, segment, gender;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** How many such groups are there, and how many contain exactly **one** customer? Why is a group of one a privacy problem even with no name attached? Suggest two ways to change the report so it's safe to share.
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
    ## 5. (SQL + Discussion) A view for the intern

    A marketing intern needs **monthly revenue by store country**, nothing else. Write the query
    that would sit behind a view for them:

    | Spec | |
    |---|---|
    | Source | `orders o` `JOIN stores s` on `store_id` `JOIN order_items oi` on `order_id` |
    | Columns | `country` (the store's), `month` = `date_trunc('month', o.order_date)`, `revenue` = `SUM(oi.sales_amount)` rounded to 2 decimals |
    | Grouping | one row per (`country`, `month`) |
    | Sort | `country`, then `month` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: your turn
    _df = mo.sql(
        f"""
        -- Item 5: replace this preview with your query, then run the cell.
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
    > 💬 **Discuss:** How many rows does it return? Why is granting the intern access to this view safer than granting them `SELECT` on `orders`, `order_items`, and `customers`? What can they no longer find out?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (SQL + Discussion: debug it) The mistyped `DELETE`

    A clean-up job was meant to delete orders from before 2020, but the date was mistyped:

    ```sql
    DELETE FROM orders WHERE order_date < DATE '2022-01-01';
    ```

    **Don't run it.** Instead, preview it with two queries:

    - **(a)** one row with `intended` (orders with `order_date < DATE '2020-01-01'`) and
      `mistyped` (orders with `order_date < DATE '2022-01-01'`);
    - **(b)** one row with `order_items`, `payments`, `shipments`: how many rows of each table
      belong to the orders the mistyped statement would delete.
    """)
    return


@app.cell
def _(con, mo):
    # Item 6(a): your turn
    _df = mo.sql(
        f"""
        -- Item 6(a): replace this preview with your query, then run the cell.
        -- one row: intended, mistyped
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 6(b): your turn
    _df = mo.sql(
        f"""
        -- Item 6(b): replace this preview with your query, then run the cell.
        -- one row: order_items, payments, shipments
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
    > 💬 **Discuss:** In DuckDB (tables loaded from CSV) the `DELETE` would simply succeed. In the MySQL `isba_shop` database from Week 4, it would not. Why? List three other safeguards that would have caught or undone this mistake.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] give each kind of user only the permissions it needs
    - [ ] measure a condition's selectivity and say when an index helps
    - [ ] spot small groups that break anonymity
    - [ ] shape a view for a limited user
    - [ ] preview a `DELETE` with `SELECT COUNT(*)` before running it

    Next: **Session 10 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
