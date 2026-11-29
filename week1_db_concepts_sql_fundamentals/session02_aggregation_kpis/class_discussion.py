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
    # Week 1: Class Discussion 2 (Aggregation & KPIs)

    **MSIS-2402 · Session 2** · work in pairs, just before the lab · **not graded, nothing to submit**

    From rows to answers: the numbers an executive actually asks for.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `COUNT`, `SUM`, `AVG` | Aggregate functions: turn many rows into one summary number |
    | `GROUP BY` | Compute an aggregate separately for each group (e.g. per country) |
    | `HAVING` | Filter groups by an aggregate result, after grouping |
    | `WHERE` vs. `HAVING` | `WHERE` filters rows *before* grouping, so it can't use aggregates |
    | `ORDER BY` an aggregate | Rank groups, e.g. countries by total revenue |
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
    CREATE OR REPLACE TABLE sales AS SELECT * FROM read_csv_auto('data/sales_dataset.csv');
    ```

    3. Work through the items with your partner. Items marked **(Discussion)** have no SQL:
       be ready to explain your reasoning out loud. Each **(SQL)** item has a starter cell
       that only previews a table: replace its query with yours and run it (Ctrl/Cmd + Enter).
    """)
    return


@app.cell
def _(Path, duckdb, mo):
    TABLES = {
        "sales": "data/sales_dataset.csv",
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
def _(con, mo, n):
    mo.md(f"""
    ## The `sales` table

    {n['sales']:,} transactions in {con.execute("SELECT COUNT(DISTINCT country) FROM sales").fetchall()[0][0]} countries
    ({", ".join(r[0] for r in con.execute("SELECT DISTINCT country FROM sales ORDER BY 1").fetchall())}) and
    {con.execute("SELECT COUNT(DISTINCT product) FROM sales").fetchall()[0][0]} products
    ({", ".join(r[0] for r in con.execute("SELECT DISTINCT product FROM sales ORDER BY 1").fetchall())}).
    Columns: `order_id`, `country`, `product`, `price` (unit price), `quantity`,
    `sales_amount` (the transaction's revenue).
    """)
    return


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
    ## 1. (Discussion) From rows to answers

    An executive almost never asks "show me all {n['sales']:,} transactions." They ask "what's our
    total revenue?" or "which market is strongest?"

    > 💬 **Discuss:** What does an aggregate function (`COUNT`, `SUM`, `AVG`, …) do that turns
    > {n['sales']:,} rows into an answer to a question like that?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) Three KPIs

    Write three separate queries, each returning one number:

    - `n_transactions` = `COUNT(*)`
    - `total_revenue` = `SUM(sales_amount)`
    - `avg_price` = `AVG(price)`, rounded to 2 decimals
    """)
    return


@app.cell
def _(con, mo):
    # Item 2a: your turn
    _df = mo.sql(
        f"""
        -- Item 2a: replace this preview with your query, then run the cell.
        -- one number: n_transactions
        SELECT *
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 2b: your turn
    _df = mo.sql(
        f"""
        -- Item 2b: replace this preview with your query, then run the cell.
        -- one number: total_revenue
        SELECT *
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 2c: your turn
    _df = mo.sql(
        f"""
        -- Item 2c: replace this preview with your query, then run the cell.
        -- one number: avg_price (rounded to 2 decimals)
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
def _(mo):
    mo.md(r"""
    ## 3. (SQL + Discussion) Revenue by country

    | Spec | |
    |---|---|
    | Columns | `country`, `revenue` = `SUM(sales_amount)` |
    | Grouping | one row per country |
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
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Which market leads? By what percentage does it beat the weakest market: (leader − weakest) ÷ weakest × 100, to 1 decimal?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (SQL + Discussion) Only the big markets

    Only the countries whose total revenue is **more than $95,000**.

    | Spec | |
    |---|---|
    | Columns | `country`, `revenue` |
    | Sort | `revenue` descending |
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
    > 💬 **Discuss:** Why does this need `HAVING` instead of `WHERE`? What happens if you write `WHERE SUM(sales_amount) > 95000` instead? (Try it: edit your query in the cell above.)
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
    ## 5. (SQL + Discussion) Volume vs. value, per product

    | Spec | |
    |---|---|
    | Columns | `product`, `revenue` = `SUM(sales_amount)`, `n_transactions` = `COUNT(*)`, `avg_price` = `AVG(price)` rounded to 2 decimals |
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
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > 💬 **Discuss:** Is the product with the most transactions also the one with the highest average price? What does that tell you about whether this business's revenue is driven more by *volume* (many cheaper sales) or *value* (fewer, pricier sales)?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (Discussion: debug it) The query that won't run

    A classmate's query throws an error. The cell below runs it exactly as written:
    """)
    return


@app.cell
def _(con, duckdb, mo):
    _sql = """
    SELECT country, SUM(sales_amount)
    FROM sales
    WHERE SUM(sales_amount) > 90000;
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
    > 💬 **Discuss:** Explain in your own words *why* `WHERE` refuses to filter on
    > `SUM(sales_amount)`, even though the query "looks" like it should work.

    Then rewrite it so it returns each country whose total revenue is above 90,000, with columns
    `country`, `revenue`. (The original is missing one more clause, too.)
    """)
    return


@app.cell
def _(con, mo):
    # Item 6 (rewrite): your turn
    _df = mo.sql(
        f"""
        -- Item 6 (rewrite): replace this preview with your query, then run the cell.
        -- columns: country, revenue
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

    - [ ] compute `COUNT`, `SUM`, `AVG` and round the result
    - [ ] group with `GROUP BY` and sort groups by an aggregate
    - [ ] explain why `WHERE` can't use an aggregate and `HAVING` can

    Next: **Session 2 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
