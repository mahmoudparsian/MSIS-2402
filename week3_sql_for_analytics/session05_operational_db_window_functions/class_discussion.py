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
    # Week 3: Class Discussion 1 (Window Functions)

    **MSIS-2402 · Session 5** · work in pairs, just before the lab · **not graded, nothing to submit**

    Items 1–4 and 6 use the small table `sales` (`data/product_orders.csv`); item 5 uses the course database (`stores`, `orders`, `order_items`, `products`, copied into `data/oltp_database/`).

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `OVER (...)` | Makes a function a window function: computes across rows but keeps every row |
    | `RANK()` / `DENSE_RANK()` | Number rows by rank; they differ in the number given after a tie |
    | `SUM(...) OVER (ORDER BY ...)` | Running total: a cumulative sum in date order |
    | `PARTITION BY` | Restart the window calculation for each group (e.g. per country) |
    | `CASE WHEN ... THEN ... END` | Label rows based on conditions (e.g. High / Medium / Low) |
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
    CREATE OR REPLACE TABLE sales AS SELECT * FROM read_csv_auto('data/product_orders.csv');
    CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('data/oltp_database/stores.csv');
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
        "sales": "data/product_orders.csv",
        "stores": "data/oltp_database/stores.csv",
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
    ## 1. (Discussion) `GROUP BY` vs. a window

    Both `GROUP BY` and a window function (`... OVER (...)`) can compute a `SUM()`.

    > 💬 **Discuss:** What's the difference in how many rows come back? If you wanted to show a
    > transaction's `sales_amount` **and** its product's total revenue side by side in the same
    > row, which one could do that?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Rank the products by revenue

    | Spec | |
    |---|---|
    | Columns | `product`, `revenue` = `SUM(sales_amount)`, `revenue_rank` = `RANK() OVER (ORDER BY SUM(sales_amount) DESC)` |
    | Grouping | one row per product |
    | Sort | `revenue_rank` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 2: your turn
    _df = mo.sql(
        f"""
        -- Item 2: replace this preview with your query, then run the cell.
        SELECT *
        FROM sales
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
def _(con, mo, n):
    mo.md(f"""
    ## 3. (SQL + Discussion) `RANK()` vs. `DENSE_RANK()`

    Rank **all {n['sales']:,}** transactions by `sales_amount`.

    | Spec | |
    |---|---|
    | Columns | `order_id`, `product`, `sales_amount`, `rnk` = `RANK() OVER (ORDER BY sales_amount DESC)`, `drnk` = `DENSE_RANK() OVER (ORDER BY sales_amount DESC)` |
    | Sort | `sales_amount` descending, then `order_id` |

    {con.execute("SELECT COUNT(*) FROM (SELECT sales_amount FROM sales GROUP BY 1 HAVING COUNT(*) = 2)").fetchall()[0][0]}
    `sales_amount` values appear twice (ties). Find the two transactions with `sales_amount = 2580`
    and the transaction right below them.
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        SELECT *
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** What do `rnk` and `drnk` give the tied pair, and what does each give the next row? Which would you use to say "this is the Nth-highest sale" in a report, and which for "there are N distinct sale-value tiers"?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (SQL + Discussion) A running total

    | Spec | |
    |---|---|
    | Columns | `order_date`, `order_id`, `sales_amount`, `running_total` = `SUM(sales_amount) OVER (ORDER BY order_date, order_id)` |
    | Sort | `order_date`, then `order_id` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 4: your turn
    _df = mo.sql(
        f"""
        -- Item 4: replace this preview with your query, then run the cell.
        SELECT *
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Skim the result: are there noticeably "flat" stretches (the running total barely moves for a few rows) or "steep" ones (it jumps a lot)? What would each pattern mean for the business, and what would you check before assuming either one is real rather than day-to-day noise?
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
    ## 5. (SQL + Discussion) Rank categories within each country

    | Spec | |
    |---|---|
    | Source | `stores s` `JOIN orders o` on `store_id` `JOIN order_items oi` on `order_id` `JOIN products p` on `product_id` |
    | Columns | `country` (the store's), `category` (from `products`), `revenue` = `SUM(oi.sales_amount)`, `rank_in_country` = `RANK() OVER (PARTITION BY s.country ORDER BY SUM(oi.sales_amount) DESC)` |
    | Grouping | one row per (country, category) |
    | Sort | `country`, then `rank_in_country` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: your turn
    _df = mo.sql(
        f"""
        -- Item 5: replace this preview with your query, then run the cell.
        SELECT *
        FROM stores
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Is the #1 category the same in every country? What would happen to `rank_in_country` if you left out `PARTITION BY`?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (SQL + Discussion: debug it) `RANK()` of what?

    A classmate runs this query. The cell below runs it exactly as written:
    """)
    return


@app.cell
def _(con, duckdb, mo):
    _sql = """
    SELECT product, RANK()
    FROM sales;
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
    > 💬 **Discuss:** What is missing from `RANK()`? Without it, what would the ranking even be
    > ranking *by*?

    Then write **one** query that ranks the products by revenue **and** labels each one:

    | Spec | |
    |---|---|
    | Columns | `product`, `revenue` = `SUM(sales_amount)`, `revenue_rank` (as in item 2), `segment` |
    | `segment` (use `CASE`) | `'High'` if revenue is above 50,000; `'Medium'` if above 20,000; otherwise `'Low'` |
    | Sort | `revenue_rank` |
    """)
    return


@app.cell
def _(con, mo):
    # Item 6 (rank + segment): your turn
    _df = mo.sql(
        f"""
        -- Item 6 (rank + segment): replace this preview with your query, then run the cell.
        SELECT *
        FROM sales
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

    - [ ] explain why a window function keeps every row and `GROUP BY` doesn't
    - [ ] tell `RANK()` from `DENSE_RANK()` after a tie
    - [ ] write a running total with `SUM(...) OVER (ORDER BY ...)`
    - [ ] restart a ranking per group with `PARTITION BY`
    - [ ] label rows with `CASE WHEN`

    Next: **Session 5 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
