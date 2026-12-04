# Downloading Course Files

[← Course home](../README.md) · **Course information**

## 📦 One ZIP File per Week and per Session's Labs — No Git Needed

You do **not** need git. Each week of the course, and each session's labs,
is ready as **one ZIP file**. Click a link, unzip the file, and you have
everything for that week or that lab — **including the course data**
(a week ZIP has `datasets/oltp_database/`; a lab ZIP has the session's own `data/` folder),
so the notebooks run without anything else.

## ⬇️ Weeks — Slides, Notebooks, Class Discussions

| Week | Module | Download |
|:---:|---|---|
| 1 | Database Concepts and SQL Fundamentals | [`week1_db_concepts_sql_fundamentals.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week1_db_concepts_sql_fundamentals.zip) |
| 2 | Working with Multiple Tables and Complex Queries | [`week2_multi_table_complex_queries.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week2_multi_table_complex_queries.zip) |
| 3 | SQL for Data Analytics | [`week3_sql_for_analytics.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week3_sql_for_analytics.zip) |
| 4 | Introduction to Web Database Applications | [`week4_web_db_applications.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week4_web_db_applications.zip) |
| 5 | Modern Data Systems and Database Management | [`week5_modern_data_systems.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/week5_modern_data_systems.zip) |

## ⬇️ Labs — One ZIP per Session

A session's lab ZIP exists **from the moment that session's labs are
released** (in class, at the start of the lab block). Until then its link
says "Not Found" — that is expected. When solutions are added after the
deadlines, the same link gives the updated folder (wait about a minute
after the release, then download).

| Session | Download | Session | Download |
|:---:|---|:---:|---|
| 1 | [`session01-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session01-labs.zip) | 6 | [`session06-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session06-labs.zip) |
| 2 | [`session02-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session02-labs.zip) | 7 | [`session07-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session07-labs.zip) |
| 3 | [`session03-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session03-labs.zip) | 8 | [`session08-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session08-labs.zip) |
| 4 | [`session04-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session04-labs.zip) | 9 | [`session09-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session09-labs.zip) |
| 5 | [`session05-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session05-labs.zip) | 10 | [`session10-labs.zip`](https://github.com/mahmoudparsian/MSIS-2402/releases/download/weekly-zips/session10-labs.zip) |

Session *N*'s labs are in `LABS/weekW/sessionNN/` (two sessions per week):
Session 1 = `week1/session01`, Session 2 = `week1/session02`,
Session 3 = `week2/session03`, … Session 10 = `week5/session10`.

## 🗂️ What Is Inside a ZIP File

Each ZIP file holds **one folder**, laid out exactly like the course
repository, so every notebook finds its data. For example:

```
week1_db_concepts_sql_fundamentals.zip
└── MSIS-2402-week1_db_concepts_sql_fundamentals/
    ├── week1_db_concepts_sql_fundamentals/
    │   ├── session01_single_table_sql/      ← Session 1
    │   └── session02_aggregation_kpis/      ← Session 2
    └── datasets/oltp_database/          ← the course data

session01-labs.zip
└── MSIS-2402-session01-labs/
    └── LABS/week1/session01/                 ← Lab A, Lab B (and solutions, once added)
        └── data/                             ← this lab's data
```

Keep the folders exactly as they come out of the ZIP — don't move a
notebook out of its folder, or it can't find its data (`datasets/` or `data/`).

## 🍎 On a MacBook

Example: Session 1's lab.

1. Click the link. The file goes to your **Downloads** folder.
2. Double-click the ZIP file. macOS creates the folder
   `MSIS-2402-session01-labs` next to it.
3. Open **Terminal** and go into the lab's folder:

   ```bash
   cd ~/Downloads/MSIS-2402-session01-labs/LABS/week1/session01
   ```

4. Open the notebook with Marimo:

   ```bash
   marimo edit session01_lab_a_student_marimo.py
   ```

For a week ZIP, the folder to `cd` into is the session folder that holds the
notebook — for Session 1:
`cd ~/Downloads/MSIS-2402-week1_db_concepts_sql_fundamentals/week1_db_concepts_sql_fundamentals/session01_single_table_sql`.
Each week's `README.md` (inside the ZIP) lists the folder and command for
every notebook.

## 🪟 On Windows

Example: Session 1's lab.

1. Click the link. The file goes to your **Downloads** folder.
2. Right-click the ZIP file, choose **Extract All…**, then click **Extract**.

   > ⚠️ Do **not** just double-click the ZIP and open the notebooks from
   > there. Windows only shows a preview, and the notebooks cannot find
   > their data. Always **Extract All** first.

3. Windows puts the files in a folder named after the ZIP file, so the
   path has one extra level. This is normal:

   ```
   Downloads\session01-labs\MSIS-2402-session01-labs\LABS\week1\session01
   ```

4. Open **PowerShell** and go into that folder:

   ```powershell
   cd $HOME\Downloads\session01-labs\MSIS-2402-session01-labs\LABS\week1\session01
   ```

5. Open the notebook with Marimo:

   ```powershell
   marimo edit session01_lab_a_student_marimo.py
   ```

If `marimo` is "not recognized", see the installation guide in
[`software_installation/`](../software_installation/README.md).

## 🔄 Getting Updates

The ZIP files are **rebuilt automatically** about one minute after the
course files change. The link always gives the newest version.

If you download a ZIP again, **first save a copy of any file you changed**
(for example your lab notebook, already renamed
`lastname_firstname_…`) — on a Mac the new download unzips into a new
folder (e.g. `MSIS-2402-session01-labs 2`); on Windows **Extract All** may
ask to replace files.

When the files were last updated: the
[Releases page](https://github.com/mahmoudparsian/MSIS-2402/releases/tag/weekly-zips),
line **"Last updated"**.

## 🖥️ Optional: Stay Up to Date with GitHub Desktop

The ZIP files above are all you need. If you would rather get every update
with one click, you can use the free
[GitHub Desktop](https://desktop.github.com/) app (Mac and Windows).
This is **optional**.

**Do I need a GitHub account?** No. The course repository is public, so you
can download it without signing in. A free account doesn't hurt, but the
course never asks for one.

**Once: download the course**

1. Install GitHub Desktop and open it.
2. On the welcome screen, **skip** signing in. If it asks for a name and
   email for Git, any values are fine (you won't upload anything).
3. **File → Clone repository… → URL** tab, paste
   `https://github.com/mahmoudparsian/MSIS-2402`, choose a folder (for
   example `Documents/GitHub`), and click **Clone**.

**Every time: get the newest files (a "pull")**

All in GitHub Desktop, no command line needed:

1. Open GitHub Desktop. At the top left, **Current repository** should
   show the course repository you cloned (if not, click it and choose it).
2. Click **Fetch origin** (top bar). GitHub Desktop checks for new files.
3. If the button now says **Pull origin** (with a number, e.g. "↓ 3"),
   click it. Your folder now has the newest files.
   If the button stays **Fetch origin**, you already have them.

Do this before each class and before you start a lab. To see the files,
click **Repository → Show in Finder** (Mac) or **Show in Explorer**
(Windows).

**Three rules, so updates always work**

1. ⚠️ **Work on a renamed copy, never on the original file.** `marimo edit`
   saves your changes into the notebook file itself, and a changed original
   can block the next pull. Before you start a lab or notebook, duplicate
   the file **in the same folder** (Mac Finder: **File → Duplicate**;
   Windows: copy and paste it) and rename the copy, for example
   `lastname_firstname_<original name>.py` (or the name your lab
   instructions ask for). Then open the copy: `marimo edit lastname_firstname_….py`.
   Same folder, so it still finds its data; a pull never touches your copy.
2. **If a pull is blocked by "changes",** you edited an original file.
   In the **Changes** tab (left), right-click that original file →
   **Discard changes…**, then pull again. Your own renamed copies are
   listed there too — leave them alone; they never block a pull. Avoid
   **Discard all changes**: it would also remove your copies (they go to
   the Trash / Recycle Bin).
3. **You still submit on Camino**, as the lab instructions say, never
   through GitHub.

## ❓ Common Questions

**What are "Source code (zip)" and "Source code (tar.gz)" on the
Releases page?** GitHub adds these two files to every release. They hold
the **whole** course repository. Ignore them and download a `week…` or
`sessionNN-labs` ZIP instead.

**Why are the ZIPs several MB?** Each one includes the data it needs
(a week ZIP: `datasets/oltp_database/`, 100,000 orders and 300,000 order items;
a lab ZIP: its session's `data/` folder), so it works on its own.

**Can I download `tutorials/`, `data_stories/`, or everything at once?**
Not as these ZIPs. For the whole course, use the green **Code** button
on the [repository page](https://github.com/mahmoudparsian/MSIS-2402) →
**Download ZIP**.

**I already use git. Do I need these ZIPs?** No — `git pull` gives you the
same files.

**A link says "Not Found."** For a lab, the session's labs may not be
released yet. Otherwise, wait a minute and try again; if it still fails,
tell the instructor ([`QUESTIONS_and_OFFICE_HOURS.md`](QUESTIONS_and_OFFICE_HOURS.md)).

---

*MSIS-2402 — Database Management Systems: Fundamentals of SQL — Winter 2027*
