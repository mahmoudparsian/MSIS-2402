# Week 4 — Introduction to Web Database Applications

[← Week 3](../week3_sql_for_analytics/README.md) · [Course home](../README.md) · **Week 4 of 5** · [Week 5 →](../week5_modern_data_systems/README.md)

⬇️ **No git?** Download this week as one ZIP (with the course data): [`week4_web_db_applications.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week4_web_db_applications.zip) — [how to unzip and run](../course_information/DOWNLOADING_COURSE_FILES.md)

> This module introduces the role of databases in web and other modern
> applications. Students develop a broad understanding of application
> architecture and the relationship among user interfaces, application
> logic, and databases. Basic web technologies and a simple database-backed
> application are used to demonstrate how data moves through a real
> application.
>
> — [Department course outline](../00_start_here/department_course_outline.md)

## At a Glance

| Session | Topic | Lab (in [`LABS/`](../LABS/)) | Lab format |
|:---:|---|---|---|
| **7** | Client–server databases (MySQL) | `week4/session07/` — a database server and its clients (Lab A); constraints and views (Lab B) | Markdown handouts; you work in the `mysql` command-line client |
| **8** | Web application architecture | `week4/session08/` — a simple database-backed web application | A small Python + DuckDB web app (`shop_app_starter.py`) and Markdown handouts |

**Before Session 7 starts** (the lab needs both):

1. Install MySQL — [macOS](../software_installation/macbook/step_5_install_mysql.md) ·
   [Windows](../software_installation/windows/step_5_install_mysql.md).
2. Load the course data into it as the `isba_shop` database — the one-line
   command is in [`datasets/oltp_database/mysql/README.md`](../datasets/oltp_database/mysql/README.md).
   It finishes by printing the row count of all 7 tables (1,000 customers …
   100,000 shipments).

---

## Session 7 — Client–Server Databases (MySQL)

**Topics:** embedded vs. client–server databases · connecting and loading
data · data types and `DECIMAL` · constraints · CRUD across two clients · SQL
dialects · views · `information_schema`

| File | What it is |
|---|---|
| [`slides_01_client_server_mysql.md`](session07_client_server_mysql/slides_01_client_server_mysql.md) | Slide deck (Marp) |
| [`demo_01_client_server_mysql.sql`](session07_client_server_mysql/demo_01_client_server_mysql.sql) | Live demo — run in two terminals (A and B) connected to the `isba_shop` database; the expected output is in the comments |
| [`class_discussion.py`](session07_client_server_mysql/class_discussion.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/week4_web_db_applications/session07_client_server_mysql/class_discussion.html) | Class discussion (Marimo notebook) — warm-up before the lab; reads its own [`data/oltp_database/`](session07_client_server_mysql/data/oltp_database/) (copies of the course tables it uses) |

**Running a MySQL demo:** open two terminals (A and B) and connect each to
the course data with `mysql -u root isba_shop` (Windows:
`mysql -u root -p isba_shop`, then your root password). Run the demo file's
statements **one at a time**, in the terminal each comment names (A or B),
and compare with the expected output in the comments.

## Session 8 — Web Application Architecture

**Topics:** the three layers (user interface, application logic, database) ·
URLs · HTTP requests, responses, and status codes · forms and `GET` vs.
`POST` · routing · input validation · SQL parameters · turning rows into HTML
· a JSON API · from demo to production

| File | What it is |
|---|---|
| [`slides_01_web_app_architecture.md`](session08_web_app_architecture/slides_01_web_app_architecture.md) | Slide deck (Marp) |
| [`demo_01_store_finder.py`](session08_web_app_architecture/demo_01_store_finder.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/week4_web_db_applications/session08_web_app_architecture/demo_01_store_finder.html) | Live demo — a small "Store Finder" web app built with the Python standard library and DuckDB |
| [`class_discussion.py`](session08_web_app_architecture/class_discussion.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/week4_web_db_applications/session08_web_app_architecture/class_discussion.html) | Class discussion (Marimo notebook) — warm-up before the lab; reads its own [`data/oltp_database/`](session08_web_app_architecture/data/oltp_database/) (copies of the course tables it uses) |

**Running the web demo:** from the course repository folder (the one that
contains `README.md` and `datasets/` — `MSIS-2402-main` if you downloaded the
ZIP):

```bash
cd week4_web_db_applications/session08_web_app_architecture
python3 demo_01_store_finder.py        # Windows: python demo_01_store_finder.py
```

Then open <http://localhost:8001> in your browser. The terminal prints every
request and SQL statement as it happens. Stop the server with **Ctrl+C**.
The demo reads the shared database in `../../datasets/oltp_database/`, so it
must be started from its session folder.

---

## Labs

Each session's labs are published in [`LABS/`](../LABS/) during class — a
**Lab A** (core, 40 points, 6 tasks), done and submitted on Camino **before
class ends**, and a **Lab B** (a step more challenging, 30 points, 6 tasks),
due by **11:59 pm Pacific Time** the day after class ([how](../course_information/ASSIGNMENTS_and_GRADING.md#3-how-to-submit-a-lab)).
Solutions are added after the deadlines.

## Class Discussions

One short warm-up per session, worked in pairs before the lab. The format is
described in
[`DISCUSSIONS_README.md`](../course_information/DISCUSSIONS_README.md).

---

[← Week 3](../week3_sql_for_analytics/README.md) · [Course home](../README.md) · [Week 5 →](../week5_modern_data_systems/README.md)
