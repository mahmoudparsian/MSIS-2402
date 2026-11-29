---

marp: true

title: Week 1 — Handling NULL Pitfalls

theme: default

paginate: true

---

# slide-1: MSIS-2402 <br> Handling `NULL` Pitfalls

* Database Management Systems: Fundamentals of SQL

* Instructor: Dr. Mahmoud Parsian

* Hands-on: `notebook_02_handling_null_pitfalls.py` (same folder) runs every query in this deck on the same data

---

# slide-2: What `NULL` Means

* `NULL` = **unknown or missing** — not zero, not `false`, not an empty string

* It brings **three-valued logic**: `TRUE`, `FALSE`, and `UNKNOWN`

* `UNKNOWN` can silently **drop rows**, **skew numbers**, or **break pipelines**

* This deck: **15 pitfalls**, each with the query that surprises you and its null-safe fix

* Pitfalls 1, 3, 4, 6, 7, 10, 11, 14 use Session 1–2 SQL; the others preview joins (Session 3), subqueries and set operations (Session 4), window functions (Sessions 5–6), and DuckDB lists

---

# slide-3: Setup: the `orders` Table

```sql
CREATE OR REPLACE TABLE orders (
    order_id INT, customer_id INT,
    amount DECIMAL(10, 2), discount DECIMAL(10, 2),
    status VARCHAR, coupon_code VARCHAR, tags VARCHAR[]
);
INSERT INTO orders VALUES
    (1, 101, 100.00, 10.00, 'COMPLETED', 'SAVE10',  ['vip', 'online']),
    (2, 102, 200.00, NULL,  'COMPLETED', NULL,      ['online', NULL]),
    (3, 103, 150.00, 0.00,  'CANCELLED', 'WELCOME', []),
    (4, NULL, 50.00, NULL,  NULL,        NULL,      NULL),
    (5, 101, 120.00, 20.00, 'COMPLETED', '25',      ['vip']);
```

Five orders with `NULL`s in numbers, text, keys and lists, a `0.00` discount, and text and numeric coupon codes.

---

# slide-4: Setup: Two Small Lookup Tables

```sql
CREATE OR REPLACE TABLE blocked_customers (customer_id INT);
INSERT INTO blocked_customers VALUES (102), (NULL);

CREATE OR REPLACE TABLE customer_tiers (customer_id INT, tier VARCHAR);
INSERT INTO customer_tiers VALUES (101, 'Gold'), (102, 'Silver'), (NULL, 'Guest');
```

* `blocked_customers`: customer `102` and one `NULL`

* `customer_tiers`: `101` → Gold, `102` → Silver, `NULL` → Guest

---

# slide-5: 1. Comparisons with `=` and `!=` — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Comparing anything to `NULL` with `=`, `!=` or `<>` gives `UNKNOWN`, and `WHERE` drops `UNKNOWN` rows. You want every order that was **not** cancelled; Order `4` (`status IS NULL`) disappears.

```sql
SELECT order_id, status
FROM orders
WHERE status != 'CANCELLED'
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | status    |
|---------:|-----------|
|        1 | COMPLETED |
|        2 | COMPLETED |
|        5 | COMPLETED |

*(3 rows)*

<!-- /RESULT -->

---

# slide-6: 1. Comparisons with `=` and `!=` — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Use **`IS DISTINCT FROM`** (null-safe inequality), or add `OR status IS NULL`.

```sql
SELECT order_id, status
FROM orders
WHERE status IS DISTINCT FROM 'CANCELLED'
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | status    |
|---------:|-----------|
|        1 | COMPLETED |
|        2 | COMPLETED |
|        4 | NULL      |
|        5 | COMPLETED |

*(4 rows)*

<!-- /RESULT -->

---

# slide-7: 2. The `NOT IN` Subquery Trap — the Pitfall

`customer_id NOT IN (102, NULL)` means `customer_id != 102 AND customer_id != NULL`. The second test is `UNKNOWN` for every row, so the `AND` is never `TRUE` (`FALSE` for customer `102`, `UNKNOWN` for every other row), and no row passes.

```sql
SELECT order_id, customer_id
FROM orders
WHERE customer_id NOT IN (SELECT customer_id FROM blocked_customers)
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | customer_id |
|---------:|------------:|

*(0 rows)*

<!-- /RESULT -->

---

# slide-8: 2. The `NOT IN` Subquery Trap — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Use **`NOT EXISTS`** (it tests whether a row exists, not whether values are equal), or DuckDB's **`ANTI JOIN`**, which means the same.

```sql
SELECT o.order_id, o.customer_id
FROM orders o
WHERE NOT EXISTS (
    SELECT 1 FROM blocked_customers b
    WHERE b.customer_id = o.customer_id
)
ORDER BY o.order_id;
```

<!-- RESULT -->

| order_id | customer_id |
|---------:|------------:|
|        1 |         101 |
|        3 |         103 |
|        4 |        NULL |
|        5 |         101 |

*(4 rows)*

<!-- /RESULT -->

---

# slide-9: 2. The `NOT IN` Subquery Trap — the Fix (cont.)

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Same result with `ANTI JOIN`. Filtering the `NULL`s out of the subquery also works, but it **drops Order `4`**: `NULL != 102` is `UNKNOWN`. Pick the one your question means.

```sql
SELECT order_id, customer_id
FROM orders
WHERE customer_id NOT IN (SELECT customer_id FROM blocked_customers
                          WHERE customer_id IS NOT NULL)
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | customer_id |
|---------:|------------:|
|        1 |         101 |
|        3 |         103 |
|        5 |         101 |

*(3 rows)*

<!-- /RESULT -->

---

# slide-10: 3. Arithmetic Propagation — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Any arithmetic (`+`, `-`, `*`, `/`) with a `NULL` gives `NULL`. Net amount `amount - discount` is wiped out on Orders `2` and `4`.

```sql
SELECT order_id, amount, discount,
       amount - discount AS net_amount
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | amount | discount | net_amount |
|---------:|-------:|---------:|-----------:|
|        1 | 100.00 |    10.00 |      90.00 |
|        2 | 200.00 |     NULL |       NULL |
|        3 | 150.00 |     0.00 |     150.00 |
|        4 |  50.00 |     NULL |       NULL |
|        5 | 120.00 |    20.00 |     100.00 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-11: 3. Arithmetic Propagation — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Wrap nullable numeric columns in **`COALESCE(discount, 0.00)`** before doing arithmetic.

```sql
SELECT order_id, amount, discount,
       amount - COALESCE(discount, 0.00) AS net_amount
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | amount | discount | net_amount |
|---------:|-------:|---------:|-----------:|
|        1 | 100.00 |    10.00 |      90.00 |
|        2 | 200.00 |     NULL |     200.00 |
|        3 | 150.00 |     0.00 |     150.00 |
|        4 |  50.00 |     NULL |      50.00 |
|        5 | 120.00 |    20.00 |     100.00 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-12: 4. Aggregates Skip `NULL`s — the Pitfall

* `COUNT(discount)` counts only the non-null discounts; `COUNT(*)` counts every row

* `AVG(discount)` divides `10 + 0 + 20 = 30` by `3`, not `5`: the average looks higher

* When every value is `NULL` (Orders `2` and `4`), `SUM` returns `NULL`, not `0`

```sql
SELECT COUNT(*)                AS total_orders,
       COUNT(discount)         AS counted_discounts,
       ROUND(AVG(discount), 2) AS skewed_avg_discount,
       SUM(discount) FILTER (WHERE order_id IN (2, 4)) AS sum_orders_2_and_4
FROM orders;
```

<!-- RESULT -->

| total_orders | counted_discounts | skewed_avg_discount | sum_orders_2_and_4 |
|-------------:|------------------:|--------------------:|-------------------:|
|            5 |                 3 |                10.0 |               NULL |

*(1 row)*

<!-- /RESULT -->

---

# slide-13: 4. Aggregates Skip `NULL`s — the Fix

Decide what a missing value means. If it means `0`, **`COALESCE` before aggregating**, and wrap a `SUM` that may see only `NULL`s in `COALESCE(SUM(...), 0.00)`.

```sql
SELECT COUNT(*) AS total_orders,
       ROUND(AVG(COALESCE(discount, 0.00)), 2) AS true_avg_discount,
       COALESCE(SUM(discount) FILTER (WHERE order_id IN (2, 4)), 0.00)
           AS sum_orders_2_and_4
FROM orders;
```

<!-- RESULT -->

| total_orders | true_avg_discount | sum_orders_2_and_4 |
|-------------:|------------------:|-------------------:|
|            5 |               6.0 |               0.00 |

*(1 row)*

<!-- /RESULT -->

---

# slide-14: 5. `JOIN` on Nullable Keys — the Pitfall

A join on `=` treats `NULL = NULL` as `UNKNOWN`, so rows with `NULL` keys never match — not even Order `4` joined to itself.

```sql
SELECT a.order_id, b.order_id AS matched_order
FROM orders a
JOIN orders b ON a.customer_id = b.customer_id
WHERE a.order_id = 4;
```

<!-- RESULT -->

| order_id | matched_order |
|---------:|--------------:|

*(0 rows)*

<!-- /RESULT -->

---

# slide-15: 5. `JOIN` on Nullable Keys — the Fix

Use **`IS NOT DISTINCT FROM`** in the `ON` clause when `NULL` keys should match each other.

```sql
SELECT a.order_id, b.order_id AS matched_order
FROM orders a
JOIN orders b ON a.customer_id IS NOT DISTINCT FROM b.customer_id
WHERE a.order_id = 4;
```

<!-- RESULT -->

| order_id | matched_order |
|---------:|--------------:|
|        4 |             4 |

*(1 row)*

<!-- /RESULT -->

---

# slide-16: 6. String Concatenation — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Like arithmetic, `||` turns the **whole string** into `NULL` when any piece is `NULL` (Orders `2` and `4`).

```sql
SELECT order_id, status, coupon_code,
       status || ' - ' || coupon_code AS order_label
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | status    | coupon_code | order_label         |
|---------:|-----------|-------------|---------------------|
|        1 | COMPLETED | SAVE10      | COMPLETED - SAVE10  |
|        2 | COMPLETED | NULL        | NULL                |
|        3 | CANCELLED | WELCOME     | CANCELLED - WELCOME |
|        4 | NULL      | NULL        | NULL                |
|        5 | COMPLETED | 25          | COMPLETED - 25      |

*(5 rows)*

<!-- /RESULT -->

---

# slide-17: 6. String Concatenation — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

**`CONCAT_WS()`** (concatenate with separator) skips `NULL` arguments; **`COALESCE()`** labels the missing parts, so the label always has both halves.

```sql
SELECT order_id,
       CONCAT_WS(' - ', COALESCE(status, 'UNKNOWN'),
                        COALESCE(coupon_code, 'NONE')) AS order_label
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | order_label         |
|---------:|---------------------|
|        1 | COMPLETED - SAVE10  |
|        2 | COMPLETED - NONE    |
|        3 | CANCELLED - WELCOME |
|        4 | UNKNOWN - NONE      |
|        5 | COMPLETED - 25      |

*(5 rows)*

<!-- /RESULT -->

---

# slide-18: 7. Where `NULL`s Sort — the Pitfall

* **DuckDB**: `NULL`s **last**, for both `ASC` and `DESC`

* **PostgreSQL**: last on `ASC`, first on `DESC` · **MySQL, SQLite**: first on `ASC`

* An audit sorting `ORDER BY discount ASC` "to see the missing discounts first" finds them at the **bottom** in DuckDB

---

# slide-19: 7. Where `NULL`s Sort — the Pitfall (cont.)

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

In DuckDB the two missing discounts (Orders `2` and `4`) land at the bottom:

```sql
SELECT order_id, discount
FROM orders
ORDER BY discount ASC, order_id;
```

<!-- RESULT -->

| order_id | discount |
|---------:|---------:|
|        3 |     0.00 |
|        1 |    10.00 |
|        5 |    20.00 |
|        2 |     NULL |
|        4 |     NULL |

*(5 rows)*

<!-- /RESULT -->

---

# slide-20: 7. Where `NULL`s Sort — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Always say where `NULL`s go with **`NULLS FIRST`** or **`NULLS LAST`**, and keep a tie-breaker (`order_id`): the query then sorts the same way in every database.

```sql
SELECT order_id, discount
FROM orders
ORDER BY discount ASC NULLS FIRST, order_id;
```

<!-- RESULT -->

| order_id | discount |
|---------:|---------:|
|        2 |     NULL |
|        4 |     NULL |
|        3 |     0.00 |
|        1 |    10.00 |
|        5 |    20.00 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-21: 8. `LAG` and `IGNORE NULLS` — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

`LAG(discount)` looks at the row just before. When that row's discount is `NULL` (Orders `2`, `4`), the `NULL` is carried into the next row (Orders `3`, `5`). Order `1`'s `NULL` is different: there is no previous row.

```sql
SELECT order_id, discount,
       LAG(discount) OVER (ORDER BY order_id) AS prev_discount
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | discount | prev_discount |
|---------:|---------:|--------------:|
|        1 |    10.00 |          NULL |
|        2 |     NULL |         10.00 |
|        3 |     0.00 |          NULL |
|        4 |     NULL |          0.00 |
|        5 |    20.00 |          NULL |

*(5 rows)*

<!-- /RESULT -->

---

# slide-22: 8. `LAG` and `IGNORE NULLS` — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Add **`IGNORE NULLS`** inside `LAG(...)` to look back to the most recent non-null value.

```sql
SELECT order_id, discount,
       LAG(discount IGNORE NULLS) OVER (ORDER BY order_id)
           AS prev_non_null_discount
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | discount | prev_non_null_discount |
|---------:|---------:|-----------------------:|
|        1 |    10.00 |                   NULL |
|        2 |     NULL |                  10.00 |
|        3 |     0.00 |                  10.00 |
|        4 |     NULL |                   0.00 |
|        5 |    20.00 |                   0.00 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-23: 9. `NULL` Lists vs. `NULL` Elements — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

A list can be **`NULL`** (Order `4`), **empty** (Order `3`), or **contain** a `NULL` element (Order `2`). `len()` counts `NULL` elements, and returns `NULL` for a `NULL` list.

```sql
SELECT order_id, tags, len(tags) AS raw_tag_count
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | tags           | raw_tag_count |
|---------:|----------------|--------------:|
|        1 | [vip, online]  |             2 |
|        2 | [online, NULL] |             2 |
|        3 | []             |             0 |
|        4 | NULL           |          NULL |
|        5 | [vip]          |             1 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-24: 9. `NULL` Lists vs. `NULL` Elements — the Pitfall (cont.)

`list_contains(tags, NULL)` never answers `TRUE` — not even for Order `2`, which does hold a `NULL`:

```sql
SELECT order_id, tags,
       list_contains(tags, NULL) AS has_null_tag
FROM orders
WHERE order_id = 2;
```

<!-- RESULT -->

| order_id | tags           | has_null_tag |
|---------:|----------------|--------------|
|        2 | [online, NULL] | NULL         |

*(1 row)*

<!-- /RESULT -->

---

# slide-25: 9. `NULL` Lists vs. `NULL` Elements — the Fix

<style scoped>section { font-size: 22px; } pre, table { font-size: 18px; }</style>

**`list_filter(..., lambda x: x IS NOT NULL)`** strips `NULL` elements; **`COALESCE(tags, [])`** turns a `NULL` list into an empty one.

```sql
SELECT order_id,
       list_filter(COALESCE(tags, []),
                   lambda x: x IS NOT NULL) AS clean_tags,
       len(list_filter(COALESCE(tags, []),
                       lambda x: x IS NOT NULL)) AS valid_tag_count
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | clean_tags    | valid_tag_count |
|---------:|---------------|----------------:|
|        1 | [vip, online] |               2 |
|        2 | [online]      |               1 |
|        3 | []            |               0 |
|        4 | []            |               0 |
|        5 | [vip]         |               1 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-26: 10. `CASE col WHEN NULL` — the Pitfall

<style scoped>section { font-size: 22px; } pre, table { font-size: 18px; }</style>

A **simple** `CASE status WHEN NULL` tests `status = NULL`, which is never `TRUE`: Order `4` falls through to `ELSE`.

```sql
SELECT order_id, status,
       CASE status WHEN NULL        THEN 'Missing'
                   WHEN 'CANCELLED' THEN 'Cancelled'
                   ELSE 'Active' END AS status_bucket
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | status    | status_bucket |
|---------:|-----------|---------------|
|        1 | COMPLETED | Active        |
|        2 | COMPLETED | Active        |
|        3 | CANCELLED | Cancelled     |
|        4 | NULL      | Active        |
|        5 | COMPLETED | Active        |

*(5 rows)*

<!-- /RESULT -->

---

# slide-27: 10. `CASE col WHEN NULL` — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Use a **searched** `CASE WHEN status IS NULL THEN ...` whenever you test for `NULL`.

```sql
SELECT order_id, status,
       CASE WHEN status IS NULL       THEN 'Missing'
            WHEN status = 'CANCELLED' THEN 'Cancelled'
            ELSE 'Active' END AS status_bucket
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | status    | status_bucket |
|---------:|-----------|---------------|
|        1 | COMPLETED | Active        |
|        2 | COMPLETED | Active        |
|        3 | CANCELLED | Cancelled     |
|        4 | NULL      | Missing       |
|        5 | COMPLETED | Active        |

*(5 rows)*

<!-- /RESULT -->

---

# slide-28: 11. `GROUP BY` Puts All `NULL`s Together — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Unlike `WHERE` (`NULL = NULL` is `UNKNOWN`), `GROUP BY`, `DISTINCT` and `UNION` put all `NULL`s into **one unlabeled group** — confusing in a report or a chart.

```sql
SELECT status, COUNT(*) AS order_count, SUM(amount) AS total_amount
FROM orders
GROUP BY status
ORDER BY order_count DESC, status NULLS LAST;
```

<!-- RESULT -->

| status    | order_count | total_amount |
|-----------|------------:|-------------:|
| COMPLETED |           3 |       420.00 |
| CANCELLED |           1 |       150.00 |
| NULL      |           1 |        50.00 |

*(3 rows)*

<!-- /RESULT -->

---

# slide-29: 11. `GROUP BY` Puts All `NULL`s Together — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Label the missing group with **`COALESCE(status, 'UNKNOWN_STATUS')`** — or drop it with `WHERE status IS NOT NULL` when it doesn't belong in the report.

```sql
SELECT COALESCE(status, 'UNKNOWN_STATUS') AS grouped_status,
       COUNT(*) AS order_count, SUM(amount) AS total_amount
FROM orders
GROUP BY COALESCE(status, 'UNKNOWN_STATUS')
ORDER BY order_count DESC, grouped_status;
```

<!-- RESULT -->

| grouped_status | order_count | total_amount |
|----------------|------------:|-------------:|
| COMPLETED      |           3 |       420.00 |
| CANCELLED      |           1 |       150.00 |
| UNKNOWN_STATUS |           1 |        50.00 |

*(3 rows)*

<!-- /RESULT -->

---

# slide-30: 12. `EXCEPT` vs. an Anti-Join — the Pitfall

Set operators (`EXCEPT`, `INTERSECT`) treat `NULL` as **equal** to `NULL`: the `NULL` in `orders` is cancelled by the `NULL` in `customer_tiers`, so only `103` is left.

```sql
SELECT customer_id FROM orders
EXCEPT
SELECT customer_id FROM customer_tiers;
```

<!-- RESULT -->

| customer_id |
|------------:|
|         103 |

*(1 row)*

<!-- /RESULT -->

---

# slide-31: 12. `EXCEPT` vs. an Anti-Join — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Decide whether `NULL` keys should match. A `LEFT JOIN ... WHERE t.customer_id IS NULL` anti-join does **not** match `NULL = NULL`, so it keeps both `103` and `NULL`; use `IS NOT DISTINCT FROM` in the join for `EXCEPT`'s behavior.

```sql
SELECT DISTINCT o.customer_id
FROM orders o
LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id
WHERE t.customer_id IS NULL
ORDER BY o.customer_id NULLS LAST;
```

<!-- RESULT -->

| customer_id |
|------------:|
|         103 |
|        NULL |

*(2 rows)*

<!-- /RESULT -->

---

# slide-32: 13. `LEFT JOIN` Filter in `WHERE` — the Pitfall

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

A filter on the right-hand table in `WHERE` (`t.tier = 'Gold'`) throws away the unmatched rows, where `t.tier` is `NULL`: the `LEFT JOIN` silently becomes an `INNER JOIN`.

```sql
SELECT o.order_id, o.customer_id, t.tier
FROM orders o
LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id
WHERE t.tier = 'Gold'
ORDER BY o.order_id;
```

<!-- RESULT -->

| order_id | customer_id | tier |
|---------:|------------:|------|
|        1 |         101 | Gold |
|        5 |         101 | Gold |

*(2 rows)*

<!-- /RESULT -->

---

# slide-33: 13. `LEFT JOIN` Filter in `WHERE` — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Move the right-hand filter into the **`ON` clause**: all 5 orders stay, with `NULL` in `tier` where there is no Gold match.

```sql
SELECT o.order_id, o.customer_id, t.tier
FROM orders o
LEFT JOIN customer_tiers t ON o.customer_id = t.customer_id
                          AND t.tier = 'Gold'
ORDER BY o.order_id;
```

<!-- RESULT -->

| order_id | customer_id | tier |
|---------:|------------:|------|
|        1 |         101 | Gold |
|        2 |         102 | NULL |
|        3 |         103 | NULL |
|        4 |        NULL | NULL |
|        5 |         101 | Gold |

*(5 rows)*

<!-- /RESULT -->

---

# slide-34: 14. Divide by Zero, Bad Casts — the Pitfall

<style scoped>section { font-size: 22px; } pre, table { font-size: 18px; }</style>

Order `3` has `discount = 0.00`. In DuckDB, `amount / discount` does **not** fail: it silently returns `inf`, which spoils any `SUM` or `AVG` built on it. (Integer `//` by zero, and databases such as PostgreSQL, raise an error.)

```sql
SELECT order_id, amount, discount,
       amount / discount AS amount_to_discount_ratio
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | amount | discount | amount_to_discount_ratio |
|---------:|-------:|---------:|-------------------------:|
|        1 | 100.00 |    10.00 |                     10.0 |
|        2 | 200.00 |     NULL |                     NULL |
|        3 | 150.00 |     0.00 |                      inf |
|        4 |  50.00 |     NULL |                     NULL |
|        5 | 120.00 |    20.00 |                      6.0 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-35: 14. Divide by Zero, Bad Casts — the Pitfall (cont.)

`coupon_code` holds text such as `'SAVE10'`. `CAST(coupon_code AS INT)` raises an error and stops the **whole** query:

```sql
SELECT order_id, coupon_code, CAST(coupon_code AS INT) AS coupon_number
FROM orders
ORDER BY order_id;
```

<!-- ERROR -->

```text
Conversion Error: Could not convert string 'SAVE10' to INT32 when casting from source column coupon_code

LINE 1: SELECT order_id, coupon_code, CAST(coupon_code AS INT) AS coupon_number
                                      ^^^^^^^^^^^^^^^^^^^^^^^^
```

<!-- /ERROR -->

---

# slide-36: 14. Divide by Zero, Bad Casts — the Fix

<style scoped>section { font-size: 22px; } pre, table { font-size: 18px; }</style>

**`NULLIF(discount, 0)`** turns a `0` denominator into `NULL` (so you get `NULL`, not `inf` or an error); **`TRY_CAST`** returns `NULL` for text that isn't a number (Order `5`'s `'25'` still converts).

```sql
SELECT order_id,
       ROUND(amount / NULLIF(discount, 0), 2) AS safe_ratio,
       coupon_code,
       TRY_CAST(coupon_code AS INT) AS coupon_number
FROM orders
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | safe_ratio | coupon_code | coupon_number |
|---------:|-----------:|-------------|--------------:|
|        1 |       10.0 | SAVE10      |          NULL |
|        2 |       NULL | NULL        |          NULL |
|        3 |       NULL | WELCOME     |          NULL |
|        4 |       NULL | NULL        |          NULL |
|        5 |        6.0 | 25          |            25 |

*(5 rows)*

<!-- /RESULT -->

---

# slide-37: 15. `!= ALL` with `NULL`s — the Pitfall

`customer_id != ALL (SELECT ...)` means the same as `NOT IN (...)`. With a `NULL` in `blocked_customers`, it is never `TRUE` (`FALSE` for customer `102`, `UNKNOWN` for everyone else).

```sql
SELECT order_id, customer_id
FROM orders
WHERE customer_id != ALL (SELECT customer_id FROM blocked_customers)
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | customer_id |
|---------:|------------:|

*(0 rows)*

<!-- /RESULT -->

---

# slide-38: 15. `!= ALL` with `NULL`s — the Fix

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

Keep the `NULL`s out of the subquery, or use `NOT EXISTS`. As in pitfall 2, the two differ on Order `4`: this version drops it, `NOT EXISTS` keeps it.

```sql
SELECT order_id, customer_id
FROM orders
WHERE customer_id != ALL (SELECT customer_id FROM blocked_customers
                          WHERE customer_id IS NOT NULL)
ORDER BY order_id;
```

<!-- RESULT -->

| order_id | customer_id |
|---------:|------------:|
|        1 |         101 |
|        3 |         103 |
|        5 |         101 |

*(3 rows)*

<!-- /RESULT -->

---

# slide-39: `NULL` Cheat Sheet (1 of 2)

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

| Situation | Trap | Null-safe version |
| :--- | :--- | :--- |
| Test for `NULL` | `col = NULL` | `col IS NULL` / `col IS NOT NULL` |
| Compare nullable values | `a != b`, `a = b` | `a IS DISTINCT FROM b`, `a IS NOT DISTINCT FROM b` |
| Exclude a list | `NOT IN (SELECT ...)`, `!= ALL (...)` | `NOT EXISTS (...)` or `ANTI JOIN` |
| Arithmetic | `amount - discount` | `amount - COALESCE(discount, 0)` |
| Aggregates | `AVG(col)`, `SUM(col)` | decide: `AVG(COALESCE(col, 0))`, `COALESCE(SUM(col), 0)` |
| Join on a nullable key | `ON a.k = b.k` | `ON a.k IS NOT DISTINCT FROM b.k` (if `NULL`s should match) |
| Concatenate text | `a \|\| b` | `CONCAT_WS(' ', a, b)` or `COALESCE` each part |

---

# slide-40: `NULL` Cheat Sheet (2 of 2)

<style scoped>section { font-size: 24px; } pre, table { font-size: 20px; }</style>

| Situation | Trap | Null-safe version |
| :--- | :--- | :--- |
| Sort | `ORDER BY col` | `ORDER BY col NULLS FIRST` (or `LAST`), plus a tie-breaker |
| Previous value | `LAG(col)` | `LAG(col IGNORE NULLS)` |
| Lists | `len(arr)` | `len(list_filter(COALESCE(arr, []), lambda x: x IS NOT NULL))` |
| `CASE` | `CASE col WHEN NULL` | `CASE WHEN col IS NULL` |
| Group | `GROUP BY col` | `GROUP BY COALESCE(col, 'UNKNOWN')` |
| `LEFT JOIN` filter | `WHERE t.col = ...` | `ON ... AND t.col = ...` |
| Divide / convert | `a / b`, `CAST(x AS INT)` | `a / NULLIF(b, 0)`, `TRY_CAST(x AS INT)` |


*MSIS-2402 — Database Management Systems - Fundamentals of SQL — Winter 2027*
