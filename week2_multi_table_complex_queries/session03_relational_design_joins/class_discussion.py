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
    # Week 2: Class Discussion 1 (Relational Modeling & JOINs)

    **MSIS-2402 · Session 3** · work in pairs, just before the lab · **not graded, nothing to submit**

    Three small tables in this folder's `data/` (**not** the course database you'll use in the labs).

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | Primary key | Column whose value uniquely identifies each row of a table |
    | Foreign key | Column that points to the primary key of another table |
    | `INNER JOIN ... ON` | Combine rows from two tables; keeps only rows that match |
    | `LEFT JOIN` | Keep every row of the left table, matched or not (`NULL`s where not) |
    | `WHERE ... IS NULL` | After a `LEFT JOIN`, find the rows that had no match |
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
    CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('data/customers.csv');
    CREATE OR REPLACE TABLE orders AS SELECT * FROM read_csv_auto('data/orders.csv');
    CREATE OR REPLACE TABLE products AS SELECT * FROM read_csv_auto('data/products.csv');
    ```

    3. Work through the items with your partner. Items marked **(Discussion)** have no SQL:
       be ready to explain your reasoning out loud. Each **(SQL)** item has a starter cell
       that only previews a table: replace its query with yours and run it (Ctrl/Cmd + Enter).
    """)
    return


@app.cell
def _(Path, duckdb, mo):
    TABLES = {
        "customers": "data/customers.csv",
        "orders": "data/orders.csv",
        "products": "data/products.csv",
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
    ## 1. (Discussion) One giant table?

    Suppose someone merged `customers` and `orders` into one giant table, repeating each
    customer's `gender`, `country`, `segment`, and `signup_date` on every one of their orders.

    > 💬 **Discuss:** What goes wrong if that customer's country is later corrected: how many
    > rows would need to change, and what could go wrong if only some of them do?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Your first join

    Join `customers` to `orders` on `customer_id`.

    | Spec | |
    |---|---|
    | Columns | `order_id`, `country`, `order_date` |
    | Sort | `order_id` ascending |
    | Limit | 10 rows |
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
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
    ## 3. (Discussion) Primary key or foreign key?

    Look at `customers.customer_id` and `orders.customer_id`. Which is a **primary key**
    (uniquely identifies one row) and which is a **foreign key** (points to another table)?

    Check your answer: in each table, compare `COUNT(*)` with `COUNT(DISTINCT customer_id)`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 3 (customers): your turn
    _df = mo.sql(
        f"""
        -- Item 3 (customers): replace this preview with your query, then run the cell.
        -- compare COUNT(*) with COUNT(DISTINCT customer_id)
        SELECT *
        FROM customers
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 3 (orders): your turn
    _df = mo.sql(
        f"""
        -- Item 3 (orders): replace this preview with your query, then run the cell.
        -- compare COUNT(*) with COUNT(DISTINCT customer_id)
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
    > 💬 **Discuss:** Which table has a repeated `customer_id`, and what would a repeat mean?
    """)
    return


@app.cell(hide_code=True)
def _(mo, n):
    mo.md(f"""
    ## 4. (SQL + Discussion) How many rows survive an `INNER JOIN`?

    `orders` has {n['orders']:,} rows. Write an `INNER JOIN` between `customers` and `orders`
    on `customer_id` and count the rows of the result: one column, `n_rows`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 4: your turn
    _df = mo.sql(
        f"""
        -- Item 4: replace this preview with your query, then run the cell.
        -- one column: n_rows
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
    > 💬 **Discuss:** Is it {n['orders']:,}? If not, what does that tell you about how
    > `INNER JOIN` treats rows that don't find a match?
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
    ## 5. (SQL + Discussion) Who has no match?

    Use a `LEFT JOIN` with `WHERE ... IS NULL` to count, in two queries:

    - **(a)** `n_orphan_orders`: rows in `orders` whose `customer_id` doesn't exist in
      `customers` (start the join from `orders`);
    - **(b)** `n_customers_without_orders`: customers who never placed an order
      (start the join from `customers`).
    """)
    return


@app.cell
def _(con, mo):
    # Item 5(a): your turn
    _df = mo.sql(
        f"""
        -- Item 5(a): replace this preview with your query, then run the cell.
        -- one column: n_orphan_orders
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 5(b): your turn
    _df = mo.sql(
        f"""
        -- Item 5(b): replace this preview with your query, then run the cell.
        -- one column: n_customers_without_orders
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
    > 💬 **Discuss:** Are these numbers small (a handful of edge cases) or large enough to be a real problem?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (Discussion) Would you trust this report?

    Given what you found in #5: a manager asks for "total orders by country" using
    `customers c JOIN orders o ON c.customer_id = o.customer_id`.

    > 💬 **Discuss:** Would you trust that number as "all our orders, by country"? What would you
    > tell them the query actually counts, and what would you do differently if they needed a
    > count of *every* order?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] tell a primary key from a foreign key, and check one with `COUNT(DISTINCT ...)`
    - [ ] write an `INNER JOIN ... ON` and predict how many rows it keeps
    - [ ] find unmatched rows with `LEFT JOIN ... WHERE ... IS NULL`

    Next: **Session 3 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
