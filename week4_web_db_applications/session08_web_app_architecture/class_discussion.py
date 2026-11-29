# MSIS-2402 Class Discussion (the session's warm-up before the lab). Run: marimo edit class_discussion.py
import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import time
    from pathlib import Path
    return (Path, duckdb, time, mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Week 4: Class Discussion 2 (Web Application Architecture)

    **MSIS-2402 · Session 8** · work in pairs, just before the lab · **not graded, nothing to submit**

    Mainly `products`, plus `customers`, `orders`, and `order_items` (copied into `data/oltp_database/`). The web app in today's lab uses DuckDB too.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `WHERE 1 = 1` | Always-true start, so optional filters can be appended with `AND` |
    | `ORDER BY ... DESC LIMIT` | Sort and cap the rows a web page shows |
    | `CAST(... AS VARCHAR)` | Convert a value's type: numbers compared as text sort differently |
    | `COUNT(*) FILTER (WHERE ...)` | Count only rows meeting a condition; several counts in one query |
    | Query parameters (`?`) | Send user input separately from the SQL text, never pasted into it |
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
    CREATE OR REPLACE TABLE products AS SELECT * FROM read_csv_auto('data/oltp_database/products.csv');
    CREATE OR REPLACE TABLE orders AS SELECT * FROM read_csv_auto('data/oltp_database/orders.csv');
    CREATE OR REPLACE TABLE order_items AS SELECT * FROM read_csv_auto('data/oltp_database/order_items.csv');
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
        "products": "data/oltp_database/products.csv",
        "orders": "data/oltp_database/orders.csv",
        "order_items": "data/oltp_database/order_items.csv",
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
    ## 1. (Discussion) Follow one search through three layers

    On a shop's product page, a shopper picks the category **Toys**, types **100** into a
    "max price" box, and clicks Search.

    > 💬 **Discuss:** Trace that request through the three layers: the **browser** (user
    > interface), the **application** (Python code on a server), and the **database**. What does
    > each layer receive, and what does it send back? Which layer is the only one that actually
    > holds the data?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) The query the app builds

    For that search, the app you'll run today builds this query. Run it:
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT product_id, category, price
        FROM products
        WHERE 1 = 1
          AND category = 'Toys'
          AND price <= 100
        ORDER BY price DESC
        LIMIT 50;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How many rows come back, and what is the most expensive product shown? Then count all Toys
    products with no price limit: one column, `n_toys`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
        -- one column: n_toys
        SELECT *
        FROM products
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Why might a programmer start the `WHERE` with `1 = 1`?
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
    ## 3. (SQL + Discussion) The form sends text

    Everything a browser sends arrives at the app as **text**: the max-price box sends the string
    `'50'`, not the number 50. Run both counts:
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT COUNT(*) FILTER (WHERE price <= 50)                    AS as_number,
               COUNT(*) FILTER (WHERE CAST(price AS VARCHAR) <= '50') AS as_text
        FROM products;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Why are the two answers so different? List the products the text comparison counts but the
    number comparison doesn't: columns `product_id`, `price`; sorted by `price`, then
    `product_id`; first 5 rows.
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        SELECT *
        FROM products
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** What must the application do with the value from the form before it reaches SQL?
    """)
    return


@app.cell(hide_code=True)
def _(mo, n):
    mo.md(f"""
    ## 4. (SQL + Discussion) One query per customer?

    An admin page lists all {n['customers']:,} customers with their number of orders. The first
    version of the app runs one query for the customer list, then (in a Python loop) one more
    query per customer: `SELECT COUNT(*) FROM orders WHERE customer_id = ?`.

    How many queries does one page view send to the database? Write a **single** query that
    returns the same {n['customers']:,} rows: columns `customer_id`, `n_orders` (0 for a customer
    with no orders: `LEFT JOIN` and `COUNT(o.order_id)`). Then add
    `ORDER BY n_orders DESC, customer_id LIMIT 5` for the top 5 customers by order count.
    """)
    return


@app.cell
def _(con, mo):
    # Item 4: your turn
    _df = mo.sql(
        f"""
        -- Item 4: replace this preview with your query, then run the cell.
        -- columns: customer_id, n_orders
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
    **Optional: time it.** The button runs the loop version (one query per customer, with a `?`
    parameter) on this in-memory database and reports how long it takes. Run your single query
    above and compare: Marimo shows each cell's run time.
    """)
    return


@app.cell
def _(mo):
    loop_button = mo.ui.run_button(label="Run the one-query-per-customer loop")
    loop_button
    return (loop_button,)


@app.cell
def _(con, loop_button, mo, time):
    mo.stop(not loop_button.value, mo.md("*Click the button to run the loop.*"))
    _start = time.perf_counter()
    _ids = [r[0] for r in con.execute("SELECT customer_id FROM customers ORDER BY customer_id").fetchall()]
    for _cid in _ids:
        con.execute("SELECT COUNT(*) FROM orders WHERE customer_id = ?", [_cid]).fetchall()
    _secs = time.perf_counter() - _start
    mo.md(f"The loop sent **{1 + len(_ids):,} queries** in **{_secs:.2f} s**, "
          "with the database in the same process (no network).")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Why does the number of queries matter more once the database is on a separate server?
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
    ## 5. (SQL + Discussion) Who adds it up: the app or the database?

    A dashboard page shows revenue by category. **Option A:** the app runs
    `SELECT * FROM order_items` and adds up `sales_amount` per category in a Python loop.
    **Option B:** the database does the work with `GROUP BY`.

    Write Option B: columns `category` (from `order_items`), `revenue` = `SUM(sales_amount)`
    rounded to 2 decimals; sorted by `revenue` descending.
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: your turn
    _df = mo.sql(
        f"""
        -- Item 5: replace this preview with your query, then run the cell.
        SELECT *
        FROM order_items
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** How many rows does each option send from the database to the app? Which is the top category? When would Option A ever be the right choice?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (Discussion: debug it) `Kid's Toys`

    A bug report says: *"I searched for the category `Kid's Toys` and the page crashed with a SQL
    syntax error."* The search code is:

    ```python
    sql = f"SELECT product_id, category, price FROM products WHERE category = '{category}'"
    ```

    **First**, write out by hand the exact SQL string the app sent to the database when
    `category` was `Kid's Toys`. **Then** check yourself: type a category into the box below. The
    cell builds the SQL the same (unsafe) way, shows it, and runs it.
    """)
    return


@app.cell
def _(mo):
    category_box = mo.ui.text(value="Toys", label="Category typed by the user:", full_width=True)
    category_box
    return (category_box,)


@app.cell
def _(category_box, con, duckdb, mo):
    category = category_box.value
    _sql = f"SELECT product_id, category, price FROM products WHERE category = '{category}'"  # unsafe, on purpose
    try:
        _out = mo.md(f"It ran: **{len(con.execute(_sql).fetchall()):,} rows**.")
    except duckdb.Error as _e:
        _out = mo.callout(mo.md("**DuckDB says:**\n\n```text\n" + str(_e) + "\n```"), kind="danger")
    mo.vstack([mo.md("**SQL sent to the database:**\n\n```sql\n" + _sql + "\n```"), _out])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Why does it fail? A classmate suggests "just remove apostrophes from the
    > input." Why isn't that a real fix, and what else could a user type into that box? (You'll
    > explore this properly in today's Session 8 Lab B.)

    *Compare:* with a query parameter, the value travels separately from the SQL text:
    `con.execute("SELECT ... WHERE category = ?", [category])`.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] follow one request through browser → application → database
    - [ ] explain why `'50'` and `50` compare differently, and convert input first
    - [ ] replace a per-row query loop with one `LEFT JOIN` + `GROUP BY`
    - [ ] explain why user input goes in a `?` parameter, never into the SQL text

    Next: **Session 8 Lab A (the store-finder web app)**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
