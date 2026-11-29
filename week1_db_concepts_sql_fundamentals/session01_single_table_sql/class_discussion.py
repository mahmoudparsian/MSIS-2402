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
    # Week 1: Class Discussion 1 (SELECT, WHERE, ORDER BY, LIMIT)

    **MSIS-2402 · Session 1** · work in pairs, just before the lab · **not graded, nothing to submit**

    One table, `sales`: each row is one sale. Today you practise reading a table and asking it simple questions.

    ## SQL features to learn

    | SQL feature | Description |
    |---|---|
    | `SELECT` / `SELECT *` | Choose which columns to return (`*` = every column) |
    | `WHERE` with `AND` | Keep only the rows that meet every condition |
    | `ORDER BY ... DESC` | Sort the result; `DESC` puts the highest values first |
    | `LIMIT` | Return only the first N rows |
    | `DISTINCT` | Remove duplicates so each value appears once |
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
    CREATE OR REPLACE TABLE sales AS SELECT * FROM read_csv_auto('data/sales.csv');
    ```

    3. Work through the items with your partner. Items marked **(Discussion)** have no SQL:
       be ready to explain your reasoning out loud. Each **(SQL)** item has a starter cell
       that only previews a table: replace its query with yours and run it (Ctrl/Cmd + Enter).
    """)
    return


@app.cell
def _(Path, duckdb, mo):
    TABLES = {
        "sales": "data/sales.csv",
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

    {n['sales']:,} rows, one per sale, dated {con.execute("SELECT MIN(sale_date) FROM sales").fetchall()[0][0]}
    to {con.execute("SELECT MAX(sale_date) FROM sales").fetchall()[0][0]}.

    | Column | Meaning |
    |---|---|
    | `sale_id` | one number per sale |
    | `sale_date` | the day of the sale |
    | `product_id` | the product sold |
    | `product_category` | one of {con.execute("SELECT COUNT(DISTINCT product_category) FROM sales").fetchall()[0][0]} categories |
    | `quantity` | units sold |
    | `unit_price` | price of one unit |
    | `total_amount` | `unit_price × quantity` |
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
def _(mo):
    mo.md(r"""
    ## 1. (Discussion) What is one row?

    Pick one row of `sales` in your head (or in the preview above).

    > 💬 **Discuss:** What real-world event does that one row represent? Name one thing a *column* tells you about that event, and one thing a *row* tells you that a single column alone couldn't.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. (SQL) All columns vs. chosen columns

    Write two queries:

    - **(a)** every column and every row of `sales`;
    - **(b)** only `sale_date`, `product_category`, and `total_amount` (in that order),
      sorted by `sale_date` ascending, ties by `sale_id`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 2(a): your turn
    _df = mo.sql(
        f"""
        -- Item 2(a): replace this preview with your query, then run the cell.
        SELECT *
        FROM sales
        LIMIT 5;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 2(b): your turn
    _df = mo.sql(
        f"""
        -- Item 2(b): replace this preview with your query, then run the cell.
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
    > 💬 **Discuss:** Why might an analyst prefer (b) in a real report?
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
    ## 3. (SQL + Discussion) Guess first, then count

    **Before running anything**, guess: are there more or fewer than 50 rows with
    `quantity >= 3` **and** `product_category = 'Electronics'`?

    Then count them: one column, `n_rows`.
    """)
    return


@app.cell
def _(con, mo):
    # Item 3: your turn
    _df = mo.sql(
        f"""
        -- Item 3: replace this preview with your query, then run the cell.
        -- one column: n_rows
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
    > 💬 **Discuss:** Was your guess right? What made you guess the way you did?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. (SQL + Discussion) The 10 highest-value sales

    | Spec | |
    |---|---|
    | Columns | `sale_id`, `product_category`, `quantity`, `unit_price`, `total_amount` |
    | Sort | `total_amount` descending; ties by `sale_id` ascending |
    | Limit | 10 rows |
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
    > 💬 **Discuss:** Look at the `quantity` column in your result. What do you notice across all 10 rows? Explain *why*, using `total_amount = unit_price × quantity`.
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
    ## 5. (SQL + Discussion) Distinct categories vs. distinct products

    Run both queries (they are given; they run as written):
    """)
    return


@app.cell
def _(con, mo):
    # Item 5: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT COUNT(DISTINCT product_category) AS n_categories FROM sales;
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    # Item 5: the query from the discussion sheet, as written
    _df = mo.sql(
        f"""
        SELECT COUNT(DISTINCT product_id)       AS n_products   FROM sales;
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo, n):
    mo.md(f"""
    > 💬 **Discuss:** Compare the two numbers with the table's {n['sales']:,} rows. What does that difference tell you about how `product_category` and `product_id` are used in this table? Would you expect a real retailer's catalog to have almost as many distinct products as sales? Why or why not?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. (SQL + Discussion) Are these the same filter?

    A classmate claims: *"`WHERE total_amount > 300` and `WHERE unit_price > 300` are basically
    the same filter."*

    Count both in **one** query: columns `n_total_over_300` (rows with `total_amount > 300`)
    and `n_price_over_300` (rows with `unit_price > 300`).

    *Hint:* `COUNT(*) FILTER (WHERE ...)` or `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` lets one
    query count two conditions.
    """)
    return


@app.cell
def _(con, mo):
    # Item 6: your turn
    _df = mo.sql(
        f"""
        -- Item 6: replace this preview with your query, then run the cell.
        -- columns: n_total_over_300, n_price_over_300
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
    > 💬 **Discuss:** Are they the same? Use `total_amount = unit_price × quantity` to explain the difference.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Before the lab: can you…

    - [ ] pick and order columns with `SELECT`, and explain why you would not always use `SELECT *`
    - [ ] combine conditions with `WHERE ... AND ...`
    - [ ] sort with `ORDER BY ... DESC` plus a tie-breaker, and cut with `LIMIT`
    - [ ] count distinct values with `COUNT(DISTINCT ...)`

    Next: **Session 1 Lab A**. The discussion is not graded; the lab is.
    """)
    return


if __name__ == "__main__":
    app.run()
