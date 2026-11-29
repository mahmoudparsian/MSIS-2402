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
    # Week 2: Class Discussion 2 (Transaction Analytics, Bigger Dataset)

    **MSIS-2402 · Session 4** · work in pairs, just before the lab · **not graded, nothing to submit**

    The course's transaction database: orders, their line items, and the products sold. This folder's `data/oltp_database/` holds a copy of the tables this discussion uses.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | Multi-table `JOIN` | Chain joins, e.g. `orders` → `order_items` → `products` |
    | Table aliases (`oi.category`) | Say which table a column comes from: required when two tables share a column name |
    | `SUM` + `GROUP BY` after a join | Aggregate the joined rows, e.g. revenue per customer |
    | `ORDER BY ... LIMIT` | Keep the top N rows, e.g. the 5 biggest customers |
    | Two-step aggregation | Sum per order first (subquery or CTE), then average those sums |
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
def _(mo, n):
    mo.md(f"""
    ## 1. (Discussion) Why two tables?

    {n['order_items']:,} `order_items` rows across {n['orders']:,} `orders` is about
    {n['order_items'] / n['orders']:.0f} items per order.

    > 💬 **Discuss:** Why does a real e-commerce system split "order" and "order item" into two
    > tables instead of one row per order with a list of products crammed into it?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Line items with their products

    Join `order_items` to `products` on `product_id`.

    | Spec | |
    |---|---|
    | Columns | every column of both tables (`SELECT *`) |
    | Sort | `order_item_id` ascending |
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
        FROM order_items
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Which column names appear twice in the result? Keep that in mind for #5.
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
    ## 3. (SQL + Discussion) Revenue by category

    | Spec | |
    |---|---|
    | Source | `order_items` |
    | Columns | `category`, `revenue` = `SUM(sales_amount)` rounded to 2 decimals |
    | Sort | `revenue` descending |
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        SELECT *
        FROM order_items
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(con, mo):
    mo.md(f"""
    > 💬 **Discuss:** The {con.execute("SELECT COUNT(DISTINCT category) FROM order_items").fetchall()[0][0]} categories land
    > within about {con.execute("WITH c AS (SELECT SUM(sales_amount) AS r FROM order_items GROUP BY category) SELECT (MAX(r) - MIN(r)) / MIN(r) * 100 FROM c").fetchall()[0][0]:.0f}% of each other
    > (roughly ${con.execute("SELECT MIN(r) / 1e6 FROM (SELECT SUM(sales_amount) AS r FROM order_items GROUP BY category)").fetchall()[0][0]:.1f}M to
    > ${con.execute("SELECT MAX(r) / 1e6 FROM (SELECT SUM(sales_amount) AS r FROM order_items GROUP BY category)").fetchall()[0][0]:.1f}M).
    > In Week 1 Discussion 2's "revenue by country", the strongest market beat the weakest by about 29%.
    > What would you tell a manager who wants to know if this business has a "star" category?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (SQL + Discussion) The top 5 customers

    | Spec | |
    |---|---|
    | Source | `orders` `JOIN` `order_items` on `order_id` |
    | Columns | `customer_id`, `revenue` = `SUM(sales_amount)` rounded to 2 decimals |
    | Grouping | one row per `customer_id` |
    | Sort | `revenue` descending; ties by `customer_id` ascending |
    | Limit | 5 rows |

    Then compute their share: (sum of the 5 revenues) ÷ (total revenue, `SUM(sales_amount)`
    over all of `order_items`) × 100.
    """)
    return


@app.cell
def _(con, mo):
    # Item 4 (top 5): your turn
    _df = mo.sql(
        f"""
        -- Item 4 (top 5): replace this preview with your query, then run the cell.
        SELECT *
        FROM orders
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 4 (share): your turn
    _df = mo.sql(
        f"""
        -- Item 4 (share): replace this preview with your query, then run the cell.
        -- the top-5 share of total revenue, in percent
        SELECT *
        FROM order_items
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(con, mo):
    mo.md(f"""
    > 💬 **Discuss:** What percentage of revenue do these 5 of the
    > {con.execute("SELECT COUNT(DISTINCT customer_id) FROM orders").fetchall()[0][0]:,} customers who placed
    > orders bring in? Is the business dependent on a handful of big customers, or is revenue spread out?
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
    ## 5. (SQL + Discussion: debug it) The ambiguous column

    This query fails. The cell below runs it exactly as written:
    """)
    return


@app.cell
def _(con, duckdb, mo):
    _sql = """
    SELECT category, SUM(sales_amount) AS revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY category;
    """
    try:
        _out = mo.ui.table(con.execute(_sql).df(), selection=None)
    except duckdb.Error as _e:
        _out = mo.callout(mo.md("**DuckDB says:**\n\n```text\n" + str(_e) + "\n```"), kind="danger")
    mo.vstack([mo.md("**Item 5, the query as written:**\n\n```sql\n" + _sql.strip() + "\n```"), _out])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Look at the columns of both `order_items` and `products` (the table overview
    > above lists them). Why does SQL refuse to run it, and what small change (a table alias in
    > front of one column name, twice) fixes it?
    """)
    return


@app.cell
def _(con, mo):
    # Item 5 (fixed): your turn
    _df = mo.sql(
        f"""
        -- Item 5 (fixed): replace this preview with your query, then run the cell.
        -- your fixed version of the query above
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
    ## 6. (SQL + Discussion) Two kinds of "average"

    The *average sales amount*, two ways, both rounded to 2 decimals:

    - **(a)** `avg_line_amount` = `AVG(sales_amount)` directly on `order_items`;
    - **(b)** `avg_order_value` = the average **order** total: first `SUM(sales_amount)` per
      `order_id` (a subquery or CTE), then `AVG` of those sums.
    """)
    return


@app.cell
def _(con, mo):
    # Item 6(a): your turn
    _df = mo.sql(
        f"""
        -- Item 6(a): replace this preview with your query, then run the cell.
        -- one column: avg_line_amount
        SELECT *
        FROM order_items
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
        -- one column: avg_order_value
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
    > 💬 **Discuss:** The two numbers are very different. What business question does each answer, and which one would you report if asked "what's our average order value?"
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] chain joins across three tables and aggregate the result
    - [ ] qualify a shared column name with a table alias (`oi.category`)
    - [ ] keep the top N with `ORDER BY ... LIMIT` and a tie-breaker
    - [ ] aggregate in two steps (sum per order, then average)

    Next: **Session 4 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
