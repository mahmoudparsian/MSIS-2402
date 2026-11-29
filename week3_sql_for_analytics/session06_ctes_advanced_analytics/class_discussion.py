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
    # Week 3: Class Discussion 2 (CTEs & Ranking Analytics)

    **MSIS-2402 · Session 6** · work in pairs, just before the lab · **not graded, nothing to submit**

    The course's transaction database (copied into `data/oltp_database/`).

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `WITH` (CTE) | Name an intermediate result and query it like a table |
    | Multiple CTEs | Build a query in steps: `WITH a AS (...), b AS (...) SELECT ...` |
    | `ROW_NUMBER()` | Number rows 1, 2, 3 … with no ties: exactly one winner per group |
    | `SUM(...) OVER ()` | Empty window = the whole result; used for share-of-total |
    | Filtering on a window result | Not allowed in `WHERE`/`HAVING`: wrap the query and filter outside it |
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
    CREATE OR REPLACE TABLE products AS SELECT * FROM read_csv_auto('data/oltp_database/products.csv');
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
        "products": "data/oltp_database/products.csv",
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
    ## 1. (Discussion) Why bother with `WITH`?

    A CTE (`WITH x AS (...) SELECT ... FROM x`) can almost always be rewritten as a subquery
    (`SELECT ... FROM (...) x`).

    > 💬 **Discuss:** If they compute the same result, why bother with `WITH`? Think about a query
    > that needs the *same* intermediate result twice, or one built from three or four logical steps.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Your first CTE

    A CTE called `customer_orders` with one row per customer: `customer_id`,
    `n_orders` = `COUNT(*)` from `orders`. Then `SELECT * FROM customer_orders ORDER BY customer_id`.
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
    ## 3. (SQL + Discussion) Above-average customers

    How many customers bring in more than the average customer? Use **two** CTEs:

    - `cust_rev`: one row per customer: `customer_id`, `revenue` = `SUM(oi.sales_amount)` from
      `orders o JOIN order_items oi` on `order_id`
    - `avg_rev`: one row: `avg_revenue` = `AVG(revenue)` from `cust_rev`
    - Final query: one column, `n_above_avg` = the number of `cust_rev` rows with
      `revenue > avg_revenue`
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        -- one column: n_above_avg
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(con, mo):
    mo.md(f"""
    > 💬 **Discuss:** Out of the {con.execute("SELECT COUNT(DISTINCT customer_id) FROM orders").fetchall()[0][0]:,}
    > customers who placed orders, is it close to half, or noticeably more or fewer? What does that tell you
    > about whether revenue is evenly spread or skewed by a few big spenders?
    """)
    return


@app.cell(hide_code=True)
def _(con, mo):
    mo.md(f"""
    ## 4. (SQL + Discussion) One best seller per category

    The single best-selling product in each of the
    {con.execute("SELECT COUNT(DISTINCT category) FROM products").fetchall()[0][0]} categories.

    | Spec | |
    |---|---|
    | CTE `product_sales` | one row per (`category`, `product_id`): `category` from `products`, `revenue` = `SUM(oi.sales_amount)` from `order_items oi JOIN products p` on `product_id` |
    | Rank | `rn` = `ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC, product_id)` |
    | Keep | `rn = 1` |
    | Columns | `category`, `product_id`, `revenue` (rounded to 2 decimals) |
    | Sort | `category` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 4: your turn
    _df = mo.sql(
        f"""
        -- Item 4: replace this preview with your query, then run the cell.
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
    > 💬 **Discuss:** Why is `ROW_NUMBER()` (rather than `RANK()`) the right choice when you want *exactly one* winner per group, even if there's a tie?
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
    ## 5. (SQL + Discussion) Share of total revenue

    | Spec | |
    |---|---|
    | Inner query | one row per `category` (from `products`), `revenue` = `SUM(oi.sales_amount)` |
    | Columns | `category`, `revenue`, `revenue_share` = `revenue / SUM(revenue) OVER ()`, rounded to 4 decimals (a fraction: 0.1374 means 13.74%) |
    | Sort | `revenue` descending |
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: your turn
    _df = mo.sql(
        f"""
        -- Item 5: replace this preview with your query, then run the cell.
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
    > 💬 **Discuss:** What does an empty `OVER ()` mean? How would `PARTITION BY category` change `revenue_share`, and why would that be wrong here?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (SQL + Discussion: debug it) Filtering on a rank

    A classmate wants the top 5 products. The cell below runs their query exactly as written:
    """)
    return


@app.cell
def _(con, duckdb, mo):
    _sql = """
    SELECT product_id,
           SUM(sales_amount) AS revenue,
           RANK() OVER (ORDER BY SUM(sales_amount) DESC) AS rnk
    FROM order_items
    GROUP BY product_id
    HAVING rnk <= 5;
    """
    try:
        _out = mo.ui.table(con.execute(_sql).df(), selection=None)
    except duckdb.Error as _e:
        _out = mo.callout(mo.md("**DuckDB says:**\n\n```text\n" + str(_e) + "\n```"), kind="danger")
    mo.vstack([mo.md("**Item 6, the query as written:**\n\n```sql\n" + _sql.strip() + "\n```"), _out])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Week 1 showed that `WHERE` can't use an aggregate; this is a cousin of that
    > rule, for `HAVING` and window functions. Why is `HAVING` *also* too early for a window
    > function's result to exist?

    Then rewrite it: wrap the query (subquery or CTE) and filter with an outer `WHERE rnk <= 5`.
    Columns `product_id`, `revenue`, `rnk`; sort by `rnk`, then `product_id`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 6 (rewrite): your turn
    _df = mo.sql(
        f"""
        -- Item 6 (rewrite): replace this preview with your query, then run the cell.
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
    ---
    ## Before the lab: can you…

    - [ ] build a query in steps with one or more CTEs
    - [ ] pick exactly one row per group with `ROW_NUMBER()` and `rn = 1`
    - [ ] compute a share of total with `SUM(...) OVER ()`
    - [ ] filter on a window result by wrapping the query

    Next: **Session 6 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
