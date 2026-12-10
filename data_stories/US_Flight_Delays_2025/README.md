# US Flight Delays 2025

[← Data stories](../README.md) · **US Flight Delays 2025**

Every US domestic flight reported by the airlines in 2025: **7,001,619 flights**, 40 columns, one table
(`flight_delays`). Big enough that the database does the work and Python only draws the small results.

## Build the database (once)

Download the data (link and file list: [`data_source/README.md`](data_source/README.md)), unzip the 12 CSV
files into `data/`, then from this folder:

```bash
bash create_duckdb_database_from_csv_files.sh     # creates flights.duckdb (about 295 MB)
```

Or load straight from the ZIP in `data_as_zip/` (no unzipping; uses the `zipfs` community extension):

```bash
bash create_duckdb_database_from_zip_file.sh
```

## Notebooks

Click **👁️ View** to read a notebook in your browser first: its text, SQL, result tables and charts,
nothing to install. To run or edit it, download it and run it from this folder, e.g.
`marimo edit 01_duckdb_basic_queries.py`. Notebooks 1–5 open `flights.duckdb` **read-only**, so several can be
open at once.

| Notebook | SQL | Level |
|---|---|---|
| [`01_duckdb_basic_queries.py`](01_duckdb_basic_queries.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/01_duckdb_basic_queries.html) | `SELECT`, `WHERE`, `DISTINCT`, `ORDER BY`, `LIMIT`, `COUNT`/`AVG`, `GROUP BY` | simple |
| [`02_duckdb_intermediate_queries.py`](02_duckdb_intermediate_queries.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/02_duckdb_intermediate_queries.html) | `FILTER`, `CASE WHEN`, `HAVING`, `QUANTILE_CONT`, two-column `GROUP BY` | intermediate |
| [`03_duckdb_cte_ranking_queries.py`](03_duckdb_cte_ranking_queries.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/03_duckdb_cte_ranking_queries.html) | CTEs, `ROW_NUMBER`/`RANK`/`DENSE_RANK`, `NTILE`, `LAG`, moving average, running total, `QUALIFY` | intermediate+ |
| [`04_duckdb_cte_ranking_wasm.py`](04_duckdb_cte_ranking_wasm.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/04_duckdb_cte_ranking_wasm.html) | Notebook 3 with sliders; can also read a Parquet file (e.g. a 1% sample) | intermediate+ |
| [`05_duckdb_flight_delays_EDA.py`](05_duckdb_flight_delays_EDA.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/05_duckdb_flight_delays_EDA.html) | Exploratory analysis with date and airline filters (`SUMMARIZE`, `UNPIVOT`, binning) | review |
| [`06_duckdb_flight_delays_using_claude.py`](06_duckdb_flight_delays_using_claude.py) · [👁️ View](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/06_duckdb_flight_delays_using_claude.html) | Claude writes SQL from an English question; the notebook checks it against a reference query | AI + SQL |

*Want the big picture first? Open notebook 05's [👁️ View page](https://mahmoudparsian.github.io/MSIS-2402/data_stories/US_Flight_Delays_2025/05_duckdb_flight_delays_EDA.html)
for a tour of the data, then work through 01–04; come back to 05 at the end, when you can read every query in it.*

All charts come from [`plot_helpers.py`](plot_helpers.py) (matplotlib), so the notebook cells show only SQL,
the result table and one chart call.

The View pages are snapshots: GitHub can't run these notebooks (the data isn't in the repository), so
`build_view_pages.sh` renders them on a machine that has `flights.duckdb` and saves them in `view_pages/`.
In a View page the sliders and filters (notebooks 4 and 5) show their default settings, and notebook 6 shows
the reference answers but no Claude call (that needs your own key).

**Packages:** the course install (`duckdb>=2.0 pandas marimo matplotlib sqlglot`). Notebook 6 also needs
`pip install anthropic` and an API key.

## Notebook 6: create your `.env` file

Notebook 6 reads your Anthropic API key from a file named `.env` in this folder. The repository gives you a
template, `.env.example`; you make your own copy and put your key in it.

**1. Copy the template** (from this folder, `data_stories/US_Flight_Delays_2025/`):

| System | Command |
|---|---|
| macOS / Linux (Terminal) | `cp .env.example .env` |
| Windows (PowerShell) | `Copy-Item .env.example .env` |
| Windows (Command Prompt) | `copy .env.example .env` |

Files whose names start with a dot are hidden in Finder and File Explorer. Use the commands above, or show
hidden files (Finder: <kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>.</kbd>; File Explorer: View → Show → Hidden items).

**2. Put your key in `.env`.** Open `.env` in any text editor (VS Code, TextEdit in plain-text mode, Notepad)
and replace the placeholder after `ANTHROPIC_API_KEY=` with your key, so the line reads:

```text
ANTHROPIC_API_KEY=sk-ant-...your key...
```

No spaces around `=`, no quotes needed. Save the file under the name `.env` exactly (Notepad may add `.txt`:
choose "All files" in the Save dialog).

**3. Check it.** Open Notebook 6: the **Status** box should say `.env: found` and `API key: set`.
If you change `.env` while the notebook is open, restart the notebook.

**Keep the key private.**

- `.env` is listed in `.gitignore`, so git never uploads it; `.env.example` (no key in it) is the only one
  that belongs on GitHub. Never put your key into `.env.example`.
- Never paste the key into a notebook, an email, a chat or a screenshot.
- If a key leaks, delete it in the Anthropic Console and create a new one.

Nothing is sent to the API until you click **Ask Claude**; each click is one request (a few cents at most).

## Data traps (used in the notebooks)

- Cancelled and diverted flights have `NULL` arrival columns (`ArrDelay`, `ArrDel15`, …); one more flight
  (YX 5859 JFK → MVY, 2025-09-06) is neither cancelled nor diverted and has no arrival either.
- 4,285 cancelled flights have a departure-delay flag and 693 a taxi-out time: filter `Cancelled = 0` for departure measures.
- The five delay-cause columns are filled exactly when `ArrDel15 = 1`.
- `CRSDepTime` is text `'hhmm'`; `'2400'` means midnight.
- Route EWR → OGG is reported with two distances (4,903 and 4,904 miles).

---
*MSIS-2402 — Database Management Systems - Fundamentals of SQL — Winter 2027*
