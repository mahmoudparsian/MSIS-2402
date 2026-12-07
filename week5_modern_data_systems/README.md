# Week 5 — Modern Data Systems and Database Management

[← Week 4](../week4_web_db_applications/README.md) · [Course home](../README.md) · **Week 5 of 5**

⬇️ **No git?** Download this week as one ZIP (with the course data): [`week5_modern_data_systems.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week5_modern_data_systems.zip) — [how to unzip and run](../course_information/DOWNLOADING_COURSE_FILES.md)

> This module broadens the course beyond SQL and relational databases to
> introduce the modern data landscape and practical database management
> considerations. Students develop general awareness of different types of
> data systems, database technologies, data platforms, and the operational,
> security, performance, and governance issues involved in managing
> organizational data.
>
> — [Department course outline](../00_start_here/department_course_outline.md)

## At a Glance

| Session | Topic | Lab (in [`LABS/`](../LABS/)) | Lab format |
|:---:|---|---|---|
| **9** | Transactions, concurrency, and modern data systems | `week5/session09/` — transactions and concurrency | Lab A: Marimo notebook (DuckDB). Lab B: Markdown handout with **two** `mysql` sessions at once |
| **10** | Performance, security, and governance | `week5/session10/` — query plans and indexes; users, grants, and views | Markdown handouts in the `mysql` client |

Both live demos and three of the four graded labs use MySQL with the
`isba_shop` database loaded, as set up before
[Session 7](../week4_web_db_applications/README.md). Session 10 Lab A starts from a
**fresh** load — re-run the same load command before it.

---

## Session 9 — Transactions, Concurrency, and Modern Data Systems

**Topics:** transactions and ACID · autocommit · isolation and snapshots ·
errors inside a transaction · lost updates and locks · isolation levels ·
OLTP vs. OLAP · row vs. column storage · data warehouses and ETL · data lakes
and lakehouses · NoSQL families · cloud databases

| File | What it is |
|---|---|
| [`slides_01_transactions_modern_data.md`](session09_transactions_modern_data/slides_01_transactions_modern_data.md) | Slide deck (Marp) |
| [`demo_01_transactions_mysql.sql`](session09_transactions_modern_data/demo_01_transactions_mysql.sql) | Live demo — two terminals (A and B) connected to `isba_shop`: isolation, a consistent snapshot, and a checkout that fails halfway; the expected output is in the comments |
| [`class_discussion.py`](session09_transactions_modern_data/class_discussion.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/week5_modern_data_systems/session09_transactions_modern_data/class_discussion.html) | Class discussion (Marimo notebook) — warm-up before the lab; reads its own [`data/oltp_database/`](session09_transactions_modern_data/data/oltp_database/) (copies of the course tables it uses) |

**Running a MySQL demo:** open two terminals (A and B) and connect each to
the course data with `mysql -u root isba_shop` (Windows:
`mysql -u root -p isba_shop`, then your root password). Run the demo file's
statements **one at a time**, in the terminal each comment names (A or B),
and compare with the expected output in the comments.

## Session 10 — Performance, Security, and Governance

**Topics:** query plans (`EXPLAIN`, `EXPLAIN ANALYZE`) · indexes and
selectivity · threats · authentication vs. authorization · least privilege
with `GRANT` · defense in depth · views and roles · encryption · data
governance and classification · measuring data quality · privacy · backup
and recovery

| File | What it is |
|---|---|
| [`slides_01_performance_security_governance.md`](session10_performance_security_governance/slides_01_performance_security_governance.md) | Slide deck (Marp) |
| [`demo_01_performance_security_mysql.sql`](session10_performance_security_governance/demo_01_performance_security_mysql.sql) | Live demo — an index on `shipments`, a least-privilege account for the web application (used from a second terminal), and a backup proven by restoring it; the expected output is in the comments |
| [`class_discussion.py`](session10_performance_security_governance/class_discussion.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/week5_modern_data_systems/session10_performance_security_governance/class_discussion.html) | Class discussion (Marimo notebook) — warm-up before the lab; reads its own [`data/oltp_database/`](session10_performance_security_governance/data/oltp_database/) (copies of the course tables it uses) |

> **Note:** run `demo_01_performance_security_mysql.sql` one statement at a
> time, connected as in Session 9 — never as a single script.

---

## Labs

Each session's labs are published in [`LABS/`](../LABS/) during class — a
**Lab A** (core, 35 points, 6 tasks), done and submitted on Camino **before
class ends**, and a **Lab B** (a step more challenging, 35 points, 6 tasks),
due by **11:59 pm Pacific Time** the day after class ([how](../course_information/ASSIGNMENTS_and_GRADING.md#3-how-to-submit-a-lab)).
Solutions are added after the deadlines.

## Class Discussions

One short warm-up per session, worked in pairs before the lab. The format is
described in
[`DISCUSSIONS_README.md`](../course_information/DISCUSSIONS_README.md).

## Further Practice

- **Tutorial:** [transactions in action](../tutorials/transactions_in_action/)
  — the same transaction ideas, hands-on in DuckDB.

## Final Exam

The Final Exam covers the whole course: **2 hours, 300 points**, in a
separate exam slot after Session 10, taken in the required lock-down browser
(closed books, notes, software, Internet; no phones). It has **20
questions** — 10 multiple-choice questions on core concepts (60 points), 5
multiple-choice "which query is right?" questions (60), and 5 "write the
SQL" questions specified like the lab tasks (180) — with a reference sheet
of the course database and a list of syntax reminders. Full rules:
[Course Policy #2](../course_information/ASSIGNMENTS_and_GRADING.md#5-course-policies).

---

[← Week 4](../week4_web_db_applications/README.md) · [Course home](../README.md)
