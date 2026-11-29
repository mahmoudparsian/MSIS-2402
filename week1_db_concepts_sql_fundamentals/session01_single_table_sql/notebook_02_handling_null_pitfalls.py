import marimo

__generated_with = "0.23.10"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb

    return duckdb, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Handling `NULL` Pitfalls in DuckDB (Interactive Notebook)

    In SQL, **`NULL` represents an unknown or missing value, not zero or an empty string**. That introduces **three-valued logic** (`TRUE`, `FALSE`, and `UNKNOWN`) that can silently alter query results.

    Each of the **15 pitfalls** below is cleanly separated into:
    - **The Pitfall**: a short explanation, then the query that shows the unexpected behavior.
    - **The Fix**: a short explanation, then the corrected, null-safe DuckDB query.

    The slide deck `slides_02_handling_null_pitfalls.md` (same folder) shows the same 15 pitfalls on the same data.

    > **Looking ahead:** pitfalls 1, 3, 4, 6, 7, 10, 11 and 14 use only Session 1–2 SQL. The others preview
    > later sessions: joins (5, 13: Session 3), subqueries and set operations (2, 12, 15: Session 4),
    > window functions (8: Sessions 5–6), and DuckDB lists (9). Come back to them when you get there.
    """)
    return


@app.cell
def _(duckdb, mo):
    con = duckdb.connect(":memory:")

    con.execute("""
        CREATE TABLE orders (
            order_id INT,
            customer_id INT,
            amount DECIMAL(10, 2),
            discount DECIMAL(10, 2),
            status VARCHAR,
            coupon_code VARCHAR,
            tags VARCHAR[]
        );

        INSERT INTO orders VALUES
            (1, 101, 100.00, 10.00, 'COMPLETED', 'SAVE10',  ['vip', 'online']),
            (2, 102, 200.00, NULL,  'COMPLETED', NULL,      ['online', NULL]),
            (3, 103, 150.00, 0.00,  'CANCELLED', 'WELCOME', []),
            (4, NULL, 50.00, NULL,  NULL,        NULL,      NULL),
            (5, 101, 120.00, 20.00, 'COMPLETED', '25',      ['vip']);

        CREATE TABLE blocked_customers (
            customer_id INT
        );

        INSERT INTO blocked_customers VALUES (102), (NULL);

        CREATE TABLE customer_tiers (
            customer_id INT,
            tier VARCHAR
        );

        INSERT INTO customer_tiers VALUES
            (101, 'Gold'),
            (102, 'Silver'),
            (NULL, 'Guest');
    """)

    mo.md(
        r"""
        ## Setup: Sample Dataset
        An in-memory DuckDB database with three tables:
        - **`orders`** (5 rows, with scalar `NULL`s, a `0.00` discount, text and numeric coupon codes, and `VARCHAR[]` lists)
        - **`blocked_customers`** (2 rows: `102` and `NULL`)
        - **`customer_tiers`** (3 rows: `101` → Gold, `102` → Silver, `NULL` → Guest)
        """
    )
    return (con,)


@app.cell
def _(con, mo):
    mo.ui.tabs({
        _t: mo.ui.table(con.execute(f"SELECT * FROM {_t}").df(), selection=None)
        for _t in ["orders", "blocked_customers", "customer_tiers"]
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    # Part I: The 10 Major `NULL` Pitfalls
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Equality and Inequality Comparisons (`=` and `!=`)

    ### The Pitfall
    Comparing anything to `NULL` with `=` or `!=` evaluates to `UNKNOWN`, and `WHERE` drops `UNKNOWN` rows. Filtering with `WHERE status != 'CANCELLED'` silently drops Order `4` (`status IS NULL`).
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, status
        FROM orders
        WHERE status != 'CANCELLED'
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 1)
    Use **`IS DISTINCT FROM`** (null-safe inequality) or explicitly include `OR status IS NULL` so Order `4` is preserved.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, status
        FROM orders
        WHERE status IS DISTINCT FROM 'CANCELLED'
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 2. The `NOT IN` Subquery Trap

    ### The Pitfall
    `blocked_customers` contains `(102, NULL)`. `customer_id NOT IN (102, NULL)` expands to `customer_id != 102 AND customer_id != NULL`. The second test is `UNKNOWN` for every row, so the whole condition is never `TRUE` (it is `FALSE` for customer `102` and `UNKNOWN` for everyone else), and the query returns **0 rows**.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, customer_id
        FROM orders
        WHERE customer_id NOT IN (SELECT customer_id FROM blocked_customers)
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 2)
    Use **`NOT EXISTS`** (which tests row existence rather than value equality), DuckDB's **`ANTI JOIN`** (same meaning), or filter out `NULL` values inside the subquery.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT o.order_id, o.customer_id
        FROM orders o
        WHERE NOT EXISTS (
            SELECT 1
            FROM blocked_customers b
            WHERE b.customer_id = o.customer_id
        )
        ORDER BY o.order_id
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT o.order_id, o.customer_id
        FROM orders o
        ANTI JOIN blocked_customers b
            ON o.customer_id = b.customer_id
        ORDER BY o.order_id
        """,
        engine=con,
    )
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, customer_id
        FROM orders
        WHERE customer_id NOT IN (
            SELECT customer_id
            FROM blocked_customers
            WHERE customer_id IS NOT NULL
        )
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The fixes differ on Order `4` (`customer_id IS NULL`): `NOT EXISTS` and `ANTI JOIN` keep it, because nothing matches a `NULL`; filtering the `NULL`s out of the subquery drops it, because `NULL != 102` is `UNKNOWN`. Pick the one your question means.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 3. Arithmetic Propagation

    ### The Pitfall
    Any mathematical expression involving `NULL` produces `NULL`. Subtracting `discount` directly (`amount - discount`) wipes out the net amount on Orders `2` and `4`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            amount,
            discount,
            amount - discount AS net_amount
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 3)
    Wrap nullable numeric columns in **`COALESCE(discount, 0.00)`** before performing arithmetic.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            amount,
            discount,
            amount - COALESCE(discount, 0.00) AS net_amount
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 4. Aggregate Functions (`COUNT`, `AVG`, and `SUM` of Only `NULL`s)

    ### The Pitfall
    Aggregate functions skip `NULL`s: `COUNT(discount)` counts only 3 rows instead of 5, and `AVG(discount)` divides `10 + 0 + 20 = 30` by `3` (`10.00`) instead of `5`, inflating the average discount across all orders. And when every value in a group is `NULL` (Orders `2` and `4`), `SUM(discount)` returns `NULL`, not `0`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            COUNT(*) AS total_orders,
            COUNT(discount) AS counted_discounts,
            ROUND(AVG(discount), 2) AS skewed_avg_discount,
            SUM(discount) FILTER (WHERE order_id IN (2, 4)) AS sum_orders_2_and_4
        FROM orders
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 4)
    Decide what a missing value means. When it means `0`, wrap it in **`COALESCE(discount, 0.00)`** before aggregating, and wrap a `SUM` that may see only `NULL`s in `COALESCE(SUM(...), 0.00)`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            COUNT(*) AS total_orders,
            ROUND(AVG(COALESCE(discount, 0.00)), 2) AS true_avg_discount,
            COALESCE(SUM(discount) FILTER (WHERE order_id IN (2, 4)), 0.00) AS sum_orders_2_and_4
        FROM orders
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 5. `JOIN` Conditions on Nullable Keys

    ### The Pitfall
    Standard `=` join predicates treat `NULL = NULL` as `UNKNOWN`, so rows with `NULL` keys never match—even when self-joining Order `4` (`customer_id IS NULL`).
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT a.order_id, b.order_id AS matched_order
        FROM orders a
        JOIN orders b
            ON a.customer_id = b.customer_id
        WHERE a.order_id = 4
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 5)
    Use **`IS NOT DISTINCT FROM`** in the `ON` clause when `NULL` keys should match other `NULL` keys.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT a.order_id, b.order_id AS matched_order
        FROM orders a
        JOIN orders b
            ON a.customer_id IS NOT DISTINCT FROM b.customer_id
        WHERE a.order_id = 4
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 6. String Concatenation (`||` vs. `CONCAT_WS` / `COALESCE`)

    ### The Pitfall
    The standard SQL concatenation operator `||` returns `NULL` for the entire string if *any* operand is `NULL` (Orders `2` and `4`).
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            status,
            coupon_code,
            status || ' - ' || coupon_code AS order_label
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 6)
    Use **`CONCAT_WS()`** (which skips `NULL` arguments) or **`COALESCE()`** to supply clean fallback text. Here `COALESCE` labels the missing parts, so the label always has both halves.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            status,
            coupon_code,
            CONCAT_WS(' - ', COALESCE(status, 'UNKNOWN'), COALESCE(coupon_code, 'NONE')) AS order_label
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 7. Sorting Order (`ORDER BY` with `NULLS FIRST` / `NULLS LAST`)

    ### The Pitfall
    Where `NULL`s land in a sort depends on the database. DuckDB puts them **last** for both `ASC` and `DESC`; PostgreSQL puts them last on `ASC` but first on `DESC`; MySQL and SQLite put them first on `ASC`. A data-quality audit that sorts `ORDER BY discount ASC` "to see the missing discounts at the top" finds them at the **bottom** in DuckDB.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, discount
        FROM orders
        ORDER BY discount ASC, order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 7)
    Always make `NULL` placement explicit using **`NULLS FIRST`** (or **`NULLS LAST`**), and keep a deterministic tie-breaker (`order_id`), so the query sorts the same way in every database.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, discount
        FROM orders
        ORDER BY discount ASC NULLS FIRST, order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 8. Window Functions (`LAG` and `IGNORE NULLS`)

    ### The Pitfall
    By default, `LAG(discount)` inspects the immediately preceding row—if that row has a `NULL` discount (Orders `2` and `4`), `LAG()` propagates `NULL` into the next row (Orders `3` and `5`). (Order `1`'s `NULL` is a different case: there is no previous row.)
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            discount,
            LAG(discount) OVER (ORDER BY order_id) AS prev_discount
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 8)
    Use the **`IGNORE NULLS`** modifier inside `LAG(...)` to look back to the most recent non-null value.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            discount,
            LAG(discount IGNORE NULLS) OVER (ORDER BY order_id) AS prev_non_null_discount
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 9. Scalar `NULL` vs. `NULL` Elements Inside DuckDB `LIST`s

    ### The Pitfall
    In DuckDB list columns (`VARCHAR[]`), a list can be `NULL` itself (Order `4`: `len(NULL)` is `NULL`), empty (Order `3`: `[]`), or non-null while containing `NULL` elements (Order `2`: `['online', NULL]`, where `len(...)` counts the `NULL` element and returns `2`). And `list_contains(tags, NULL)` never answers `TRUE`, not even for Order `2`, which does hold a `NULL`: you get `NULL` (or `false`) instead.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            tags,
            len(tags) AS raw_tag_count,
            list_contains(tags, NULL) AS has_null_tag
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 9)
    Combine **`COALESCE(tags, [])`** with **`list_filter(..., lambda x: x IS NOT NULL)`** to safely strip `NULL` elements and handle `NULL` lists. To find lists that contain a `NULL`, compare the two lengths.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            tags,
            len(list_filter(COALESCE(tags, []), lambda x: x IS NOT NULL)) AS valid_tag_count,
            len(COALESCE(tags, [])) > len(list_filter(COALESCE(tags, []), lambda x: x IS NOT NULL)) AS has_null_tag
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 10. `CASE` Expression Traps (`CASE col WHEN NULL`)

    ### The Pitfall
    Simple `CASE status WHEN NULL` uses hidden `status = NULL` equality. Because `NULL = NULL` is `UNKNOWN`, the `WHEN NULL` branch **never matches** and Order `4` falls into `ELSE 'Active'`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            status,
            CASE status
                WHEN NULL THEN 'Missing'
                WHEN 'CANCELLED' THEN 'Cancelled'
                ELSE 'Active'
            END AS status_bucket
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 10)
    Always use a searched **`CASE WHEN status IS NULL THEN ...`** expression when testing for `NULL`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            status,
            CASE
                WHEN status IS NULL THEN 'Missing'
                WHEN status = 'CANCELLED' THEN 'Cancelled'
                ELSE 'Active'
            END AS status_bucket
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    # Part II: Advanced Analytical & Pipeline `NULL` Pitfalls (11–15)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 11. `GROUP BY` and `DISTINCT` Grouping Multiple `NULL`s Together

    ### The Pitfall
    Unlike `WHERE` (`NULL = NULL` is `UNKNOWN`), `GROUP BY`, `DISTINCT`, and `UNION` collapse all `NULL` values into a **single unlabeled group**, which looks ambiguous in reports and BI charts.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            status,
            COUNT(*) AS order_count,
            SUM(amount) AS total_amount
        FROM orders
        GROUP BY status
        ORDER BY order_count DESC, status NULLS LAST
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 11)
    Explicitly label missing categories with **`COALESCE(status, 'UNKNOWN_STATUS')`** (or filter `WHERE status IS NOT NULL` when invalid keys should be excluded).
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            COALESCE(status, 'UNKNOWN_STATUS') AS grouped_status,
            COUNT(*) AS order_count,
            SUM(amount) AS total_amount
        FROM orders
        GROUP BY COALESCE(status, 'UNKNOWN_STATUS')
        ORDER BY order_count DESC, grouped_status
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 12. Set Operations (`EXCEPT` / `INTERSECT`) vs. `JOIN`s

    ### The Pitfall
    Set operators (`EXCEPT`, `INTERSECT`) treat `NULL` as equal to `NULL`—so `NULL` in `orders` is cancelled out by `NULL` in `customer_tiers`, returning **only `103`**. Meanwhile, a `LEFT JOIN ... WHERE t.customer_id IS NULL` anti-join does **not** match `NULL = NULL` and returns **both `103` and `NULL`**.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT customer_id FROM orders
        EXCEPT
        SELECT customer_id FROM customer_tiers
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 12)
    Be intentional about whether `NULL` keys should match: use a `LEFT JOIN` anti-join (`t.customer_id IS NULL`) to preserve unmatched `NULL` keys, or **`IS NOT DISTINCT FROM`** in the `JOIN` when you want set-operator semantics.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT DISTINCT o.customer_id
        FROM orders o
        LEFT JOIN customer_tiers t
            ON o.customer_id = t.customer_id
        WHERE t.customer_id IS NULL
        ORDER BY o.customer_id NULLS LAST
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 13. Filtering a `LEFT JOIN` in `WHERE` vs. `ON`

    ### The Pitfall
    Placing a filter on the right-hand table inside `WHERE` (`WHERE t.tier = 'Gold'`) discards every row where `t.tier` is `NULL` (unmatched left rows), silently turning your `LEFT JOIN` into an `INNER JOIN`.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT o.order_id, o.customer_id, t.tier
        FROM orders o
        LEFT JOIN customer_tiers t
            ON o.customer_id = t.customer_id
        WHERE t.tier = 'Gold'
        ORDER BY o.order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 13)
    Move right-hand filter predicates into the **`ON` clause** (`AND t.tier = 'Gold'`) so all 5 left-hand orders are preserved with `NULL` in `t.tier` when unmatched.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT o.order_id, o.customer_id, t.tier
        FROM orders o
        LEFT JOIN customer_tiers t
            ON o.customer_id = t.customer_id
            AND t.tier = 'Gold'
        ORDER BY o.order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 14. Safe Division & Type Parsing (`NULLIF` and `TRY_CAST`)

    ### The Pitfall
    Order `3` has `discount = 0.00`, and `coupon_code` holds non-numeric strings like `'SAVE10'`. In DuckDB, `amount / discount` does **not** fail: it silently returns `inf` for Order `3`, which then spoils any `SUM` or `AVG` built on it. (Integer division `//` by zero, and other databases such as PostgreSQL, raise an error.) `CAST(coupon_code AS INT)` does raise an error and stops the whole query.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            amount,
            discount,
            amount / discount AS amount_to_discount_ratio
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell
def _(con, duckdb, mo):
    _sql = """SELECT order_id, coupon_code, CAST(coupon_code AS INT) AS coupon_number
    FROM orders
    ORDER BY order_id"""
    try:
        _out = mo.ui.table(con.execute(_sql).df(), selection=None)
    except duckdb.Error as _e:
        _out = mo.callout(mo.md("**DuckDB says:**\n\n```text\n" + str(_e) + "\n```"), kind="danger")
    mo.vstack([mo.md("```sql\n" + _sql + "\n```"), _out])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 14)
    Use **`NULLIF(discount, 0)`** to turn `0` denominators into `NULL` (so you get `NULL`, not `inf` or an error), and **`TRY_CAST(coupon_code AS INT)`** to return `NULL` for malformed strings instead of crashing (Order `5`'s `'25'` still converts).
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT
            order_id,
            amount,
            discount,
            ROUND(amount / NULLIF(discount, 0), 2) AS safe_amount_to_discount_ratio,
            coupon_code,
            TRY_CAST(coupon_code AS INT) AS coupon_number
        FROM orders
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 15. Quantified Comparisons (`ALL` / `ANY`) with `NULL`s

    ### The Pitfall
    `customer_id != ALL (SELECT customer_id FROM blocked_customers)` is logically equivalent to `NOT IN (...)`. Because `blocked_customers` contains `NULL`, the condition is never `TRUE` (`FALSE` for customer `102`, `UNKNOWN` for everyone else) and the query returns **0 rows**.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, customer_id
        FROM orders
        WHERE customer_id != ALL (SELECT customer_id FROM blocked_customers)
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The Fix (Pitfall 15)
    Exclude `NULL`s inside the subquery (`WHERE customer_id IS NOT NULL`) or rewrite the check using **`NOT EXISTS`**. As in Pitfall 2, the two differ on Order `4`: this version drops it (`NULL != 102` is `UNKNOWN`), while `NOT EXISTS` keeps it.
    """)
    return


@app.cell
def _(con, mo):
    _df = mo.sql(
        f"""
        SELECT order_id, customer_id
        FROM orders
        WHERE customer_id != ALL (
            SELECT customer_id
            FROM blocked_customers
            WHERE customer_id IS NOT NULL
        )
        ORDER BY order_id
        """,
        engine=con,
    )
    return


@app.cell(hide_code=True)
def _(con, duckdb, mo):
    # Notebook self-check: every fact stated in the text above, tested against the data.
    def _ids(sql):
        return [r[0] for r in con.execute(sql).fetchall()]

    def _raises(sql):
        try:
            con.execute(sql).fetchall()
        except duckdb.Error:
            return True
        return False

    _checks = {
        "1 pitfall": _ids("SELECT order_id FROM orders WHERE status != 'CANCELLED' ORDER BY 1") == [1, 2, 5],
        "1 fix": _ids("SELECT order_id FROM orders WHERE status IS DISTINCT FROM 'CANCELLED' ORDER BY 1") == [1, 2, 4, 5],
        "2 pitfall": _ids("SELECT order_id FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM blocked_customers)") == [],
        "2 not exists": _ids("SELECT order_id FROM orders o WHERE NOT EXISTS (SELECT 1 FROM blocked_customers b WHERE b.customer_id = o.customer_id) ORDER BY 1") == [1, 3, 4, 5],
        "2 filtered": _ids("SELECT order_id FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM blocked_customers WHERE customer_id IS NOT NULL) ORDER BY 1") == [1, 3, 5],
        "3 pitfall": _ids("SELECT order_id FROM orders WHERE amount - discount IS NULL ORDER BY 1") == [2, 4],
        "4 pitfall": con.execute("SELECT COUNT(*), COUNT(discount), SUM(discount), ROUND(AVG(discount), 2), SUM(discount) FILTER (WHERE order_id IN (2, 4)) FROM orders").fetchall() == [(5, 3, 30, 10, None)],
        "5 pitfall": _ids("SELECT a.order_id FROM orders a JOIN orders b ON a.customer_id = b.customer_id WHERE a.order_id = 4") == [],
        "6 pitfall": _ids("SELECT order_id FROM orders WHERE status || ' - ' || coupon_code IS NULL ORDER BY 1") == [2, 4],
        "7 pitfall": _ids("SELECT order_id FROM orders ORDER BY discount ASC, order_id")[-2:] == [2, 4],
        "8 pitfall": _ids("SELECT order_id FROM (SELECT order_id, LAG(discount) OVER (ORDER BY order_id) AS p FROM orders) WHERE p IS NULL ORDER BY 1") == [1, 3, 5],
        "9 pitfall": [r[0] for r in con.execute("SELECT len(tags) FROM orders ORDER BY order_id").fetchall()] == [2, 2, 0, None, 1]
        and _ids("SELECT order_id FROM orders WHERE list_contains(tags, NULL)") == []
        and con.execute("SELECT list_contains(tags, NULL) FROM orders WHERE order_id = 2").fetchall() == [(None,)],
        "10 pitfall": _ids("SELECT order_id FROM orders WHERE CASE status WHEN NULL THEN 'Missing' WHEN 'CANCELLED' THEN 'Cancelled' ELSE 'Active' END = 'Active' ORDER BY 1") == [1, 2, 4, 5],
        "11 pitfall": con.execute("SELECT COUNT(*) FROM orders WHERE status IS NULL").fetchall() == [(1,)],
        "12 pitfall": _ids("SELECT customer_id FROM orders EXCEPT SELECT customer_id FROM customer_tiers") == [103],
        "12 fix": sorted(_ids("SELECT DISTINCT o.customer_id FROM orders o LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id WHERE t.customer_id IS NULL"), key=str) == sorted([103, None], key=str),
        "13 pitfall": _ids("SELECT o.order_id FROM orders o LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id WHERE t.tier = 'Gold' ORDER BY 1") == [1, 5],
        "13 fix": len(_ids("SELECT o.order_id FROM orders o LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id AND t.tier = 'Gold'")) == 5,
        "14 inf": con.execute("SELECT isinf(amount / discount) FROM orders WHERE order_id = 3").fetchall() == [(True,)],
        "14 // raises": _raises("SELECT amount::INT // discount::INT FROM orders WHERE order_id = 3"),
        "14 cast raises": _raises("SELECT CAST(coupon_code AS INT) FROM orders"),
        "14 try_cast": _ids("SELECT order_id FROM orders WHERE TRY_CAST(coupon_code AS INT) = 25") == [5],
        "15 pitfall": _ids("SELECT order_id FROM orders WHERE customer_id != ALL (SELECT customer_id FROM blocked_customers)") == [],
        "15 fix": _ids("SELECT order_id FROM orders WHERE customer_id != ALL (SELECT customer_id FROM blocked_customers WHERE customer_id IS NOT NULL) ORDER BY 1") == [1, 3, 5],
    }
    _failed = [k for k, ok in _checks.items() if not ok]
    assert not _failed, f"These statements in the text no longer match the data: {_failed}"
    mo.md(f"*Self-check: all {len(_checks)} statements in this notebook's text match the data above.*")
    return


if __name__ == "__main__":
    app.run()
