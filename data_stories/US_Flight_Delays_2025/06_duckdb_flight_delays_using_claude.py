import marimo

__generated_with = "0.23.10"
app = marimo.App(width="full")

with app.setup:
    import json
    import os
    import textwrap

    import duckdb
    import marimo as mo
    import pandas as pd
    import sqlglot
    from sqlglot import exp

    # The Claude model to ask. Change it here if your course account uses another one.
    MODEL = "claude-opus-5-5"


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # ✈️ US Flight Delays 2025 — Notebook 6: Asking Claude to Write the SQL

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    You type a question in English; **Claude** (Anthropic's AI model) writes a DuckDB query; this notebook checks the
    query, runs it on `flights.duckdb`, and compares the result with a **reference query** written by hand.

    The lesson is the comparison. An AI model writes SQL that *looks* right, quickly. Whether it *is* right
    depends on details you have practiced in Notebooks 1–3: which rows count (cancelled flights?), how `NULL`s
    behave, how ties are broken, how numbers are rounded. **Never trust a query you have not checked.**

    ### Setup (once)

    1. Install the Anthropic Python package: `pip install anthropic`
    2. Copy `.env.example` to `.env` (same folder; macOS `cp .env.example .env`, Windows PowerShell
       `Copy-Item .env.example .env`) and put your API key after `ANTHROPIC_API_KEY=`.
       Step by step: this folder's `README.md`, "Notebook 6: create your `.env` file".
       `.env` is in `.gitignore`: **never commit it, never paste the key into a notebook.**
    3. Each question is one API call, a few cents at most. Nothing is sent until you click **Ask Claude**.

    Without a key the notebook still runs: you can read the 8 questions and run their reference queries.
    """)
    return


@app.function
def load_env_file(path):
    """Read KEY=VALUE lines from a .env file into os.environ (existing variables win)."""
    if not path.exists():
        return False
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
    return True


@app.function
def check_select_only(sql):
    """Return an error message, or None if sql is exactly one read-only query (SELECT / WITH … SELECT)."""
    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except sqlglot.errors.ParseError as error:
        return f"sqlglot could not parse the query: {error}"
    if len(statements) != 1:
        return f"expected one statement, got {len(statements)}"
    if not isinstance(statements[0], exp.Query):
        return f"only SELECT queries are allowed, got {statements[0].key.upper()}"
    return None


@app.function
def same_result(df_a, df_b):
    """True if two results hold the same values in the same order (column names may differ; floats to 2 decimals)."""
    if df_a.shape != df_b.shape:
        return False

    def normalize(df):
        out = df.copy()
        out.columns = range(out.shape[1])
        for col in out.columns:
            if pd.api.types.is_float_dtype(out[col]):
                out[col] = out[col].round(2)
        return out.astype(str).reset_index(drop=True)

    return normalize(df_a).equals(normalize(df_b))


@app.cell
def _():
    NOTEBOOK_DIR = mo.notebook_dir()
    DB_PATH = NOTEBOOK_DIR / "flights.duckdb"
    mo.stop(
        not DB_PATH.exists(),
        mo.md(
            "**`flights.duckdb` not found.** Build it once from this folder: "
            "`bash create_duckdb_database_from_csv_files.sh` (see `data_source/README.md`)."
        ),
    )
    # read_only=True is the real safety net: even a bad query cannot change the data.
    con = duckdb.connect(str(DB_PATH), read_only=True)

    env_found = load_env_file(NOTEBOOK_DIR / ".env")
    # "sk-ant-..." is the placeholder from .env.example, not a key
    _key = os.environ.get("ANTHROPIC_API_KEY", "")
    has_key = bool(_key) and _key != "sk-ant-..."
    try:
        import anthropic

        has_sdk = True
    except ImportError:
        anthropic = None
        has_sdk = False

    _status = [f"- Database: `{DB_PATH.name}` (read-only)"]
    _status.append("- `.env`: found" if env_found else "- `.env`: **not found** (copy `.env.example` to `.env`)")
    _status.append("- API key: set" if has_key else
                   "- API key: **missing** (replace the `sk-ant-...` placeholder in `.env` with your key)")
    _status.append("- `anthropic` package: installed" if has_sdk
                   else "- `anthropic` package: **missing** (`pip install anthropic`)")
    _status.append(f"- Model: `{MODEL}`")
    mo.md("**Status**\n\n" + "\n".join(_status))
    return anthropic, con, has_key, has_sdk


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## What Claude is told about the data

    Claude has never seen this database. Everything it knows comes from this **system prompt**: the table's
    columns (read from the database with `DESCRIBE`) plus the data rules a careful analyst would mention.
    Leave a rule out and watch the answers change: that is prompt engineering.
    """)
    return


@app.cell
def _(con):
    _columns = con.execute("DESCRIBE flight_delays").fetchall()
    _column_lines = "\n".join(f"  {name} {col_type}" for name, col_type, *_ in _columns)

    SYSTEM_PROMPT = f"""You write DuckDB SQL for a university SQL course.

    Database: one table, flight_delays: every US domestic flight reported in 2025 (7,001,619 rows).
    Columns:
    {_column_lines}

    Data rules:
    - Reporting_Airline is a 2-letter airline code; Origin and Dest are 3-letter airport codes.
    - DayOfWeek: 1 = Monday ... 7 = Sunday.
    - Cancelled and Diverted are 1.0 (yes) or 0.0 (no).
    - Cancelled and diverted flights never arrived: ArrDelay, ArrDel15, ArrTime are NULL for them.
    - Some cancelled flights still have DepDelay, DepDel15 and TaxiOut values; for departure measures
      count only flights with Cancelled = 0.
    - ArrDel15 = 1 means the flight arrived 15 or more minutes late.
    - CancellationCode: A = airline, B = weather, C = National Air System, D = security; NULL if not cancelled.
    - CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay (minutes) are filled
      only when ArrDel15 = 1.
    - CRSDepTime and CRSArrTime are text 'hhmm' (e.g. '0659'); '2400' means midnight.
    - Delays are in minutes (negative = early); Distance is in miles.

    Rules for your query:
    - Exactly one read-only SELECT statement (a WITH ... SELECT is fine). Never modify data.
    - Return exactly the columns the question asks for, in that order, with short snake_case aliases.
    - Follow the question's rounding, sorting and tie-breaking exactly; add no LIMIT unless asked.
    - Do not end the query with a semicolon.
    """.replace("\n    ", "\n")

    mo.accordion({"Show the system prompt": mo.md(f"```text\n{SYSTEM_PROMPT}\n```")})
    return (SYSTEM_PROMPT,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Eight questions with reference answers

    Each question is written so that two careful people would write queries with the **same result**:
    it names the columns, the rows that count, the rounding, the sort order and the tie-breaker.
    S = simple (Notebook 1 level), I = intermediate (Notebooks 2–3).
    """)
    return


@app.cell
def _():
    QUESTIONS = {
        "S1": {
            "question": "How many flights were cancelled in 2025? Return one column, cancelled_flights.",
            "reference": """
                SELECT COUNT(*) AS cancelled_flights
                FROM flight_delays
                WHERE Cancelled = 1""",
        },
        "S2": {
            "question": "How many flights did each airline operate (all flights, including cancelled ones)? "
                        "Return airline code and number of flights, most flights first, ties by airline code.",
            "reference": """
                SELECT Reporting_Airline AS airline, COUNT(*) AS flights
                FROM flight_delays
                GROUP BY Reporting_Airline
                ORDER BY flights DESC, airline""",
        },
        "S3": {
            "question": "Which 5 destination airports have the most flights (all flights, including cancelled "
                        "and diverted ones)? Return airport code and number of flights, most first, "
                        "ties by airport code.",
            "reference": """
                SELECT Dest AS airport, COUNT(*) AS flights
                FROM flight_delays
                GROUP BY Dest
                ORDER BY flights DESC, airport
                LIMIT 5""",
        },
        "S4": {
            "question": "What is the average departure delay, in minutes, of flights from SFO that were not "
                        "cancelled? Round to 2 decimals. Return one column, avg_dep_delay.",
            "reference": """
                SELECT ROUND(AVG(DepDelay), 2) AS avg_dep_delay
                FROM flight_delays
                WHERE Origin = 'SFO' AND Cancelled = 0""",
        },
        "I1": {
            "question": "For each month, what percentage of all flights was cancelled (cancelled flights divided "
                        "by all flights, times 100, rounded to 2 decimals)? Return month and percentage, "
                        "ordered by month.",
            "reference": """
                SELECT Month AS month, ROUND(100.0 * AVG(Cancelled), 2) AS cancel_pct
                FROM flight_delays
                GROUP BY Month
                ORDER BY month""",
        },
        "I2": {
            "question": "Among routes (origin, destination) with at least 5,000 flights (all flights), which 5 have "
                        "the highest average arrival delay over the flights that arrived? Return origin, "
                        "destination, number of flights (all flights) and the average arrival delay rounded to "
                        "2 decimals; highest delay first, ties by origin then destination.",
            "reference": """
                SELECT Origin AS origin, Dest AS dest, COUNT(*) AS flights,
                       ROUND(AVG(ArrDelay), 2) AS avg_arr_delay
                FROM flight_delays
                GROUP BY Origin, Dest
                HAVING COUNT(*) >= 5000
                ORDER BY avg_arr_delay DESC, origin, dest
                LIMIT 5""",
        },
        "I3": {
            "question": "For each day of the week (1 = Monday ... 7 = Sunday), what percentage of the flights that "
                        "arrived were 15 or more minutes late (rounded to 2 decimals)? Return day of week and "
                        "percentage, ordered by day of week.",
            "reference": """
                SELECT DayOfWeek AS day_of_week, ROUND(100.0 * AVG(ArrDel15), 2) AS late15_pct
                FROM flight_delays
                GROUP BY DayOfWeek
                ORDER BY day_of_week""",
        },
        "I4": {
            "question": "For each origin state, which airline has the most departures from that state (all flights)? "
                        "Break ties by airline code (alphabetically first wins). Return state, airline code and "
                        "departures, ordered by state.",
            "reference": """
                WITH state_airline AS (
                    SELECT OriginState AS state, Reporting_Airline AS airline, COUNT(*) AS departures
                    FROM flight_delays
                    GROUP BY OriginState, Reporting_Airline
                )
                SELECT state, airline, departures
                FROM state_airline
                QUALIFY ROW_NUMBER() OVER (PARTITION BY state ORDER BY departures DESC, airline) = 1
                ORDER BY state""",
        },
    }
    for _q in QUESTIONS.values():
        _q["reference"] = textwrap.dedent(_q["reference"]).strip()
    return (QUESTIONS,)


@app.cell
def _(QUESTIONS, con):
    _tabs = {}
    for _key, _q in QUESTIONS.items():
        _result = con.execute(_q["reference"]).df()
        _tabs[_key] = mo.vstack(
            [
                mo.md(f"**{_key}.** {_q['question']}"),
                mo.md(f"```sql\n{_q['reference']}\n```"),
                mo.ui.table(_result, selection=None, page_size=10),
            ]
        )
    mo.vstack([mo.md("### Reference queries and results"), mo.ui.tabs(_tabs)])
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Ask Claude

    Pick one of the 8 questions (then the notebook can compare with its reference), or type your own question
    in the box (then there is no reference: check the result yourself). Click **Ask Claude**.
    """)
    return


@app.cell
def _(QUESTIONS):
    question_pick = mo.ui.dropdown(
        options={f"{k}: {v['question'][:90]}…": k for k, v in QUESTIONS.items()},
        value=next(iter(f"{k}: {v['question'][:90]}…" for k, v in QUESTIONS.items())),
        label="Question",
        full_width=True,
    )
    own_question = mo.ui.text_area(
        placeholder="…or type your own question here (it wins over the list when not empty)",
        full_width=True,
        rows=2,
    )
    ask_button = mo.ui.run_button(label="Ask Claude")
    mo.vstack([question_pick, own_question, ask_button])
    return ask_button, own_question, question_pick


@app.function
def ask_claude(client, system_prompt, question):
    """Ask Claude for one DuckDB query. Returns (sql, explanation, usage) or raises RuntimeError."""
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=system_prompt,
        messages=[{"role": "user", "content": question}],
        output_config={
            "effort": "medium",
            # Structured output: the reply is JSON with exactly these two fields.
            "format": {
                "type": "json_schema",
                "schema": {
                    "type": "object",
                    "properties": {
                        "sql": {"type": "string", "description": "one DuckDB SELECT query"},
                        "explanation": {"type": "string", "description": "2-4 sentences, plain English"},
                    },
                    "required": ["sql", "explanation"],
                    "additionalProperties": False,
                },
            },
        },
        # If a safety check declines the request, the API retries it on a suitable fallback model.
        betas=["server-side-fallback-2026-07-01"],
        extra_body={"fallbacks": "default"},
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined this request. Try rephrasing the question.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("The answer was cut off (max_tokens). Try a simpler question.")

    text = next(block.text for block in response.content if block.type == "text")
    answer = json.loads(text)
    return answer["sql"].strip().rstrip(";"), answer["explanation"], response.usage


@app.cell
def _(
    QUESTIONS,
    SYSTEM_PROMPT,
    anthropic,
    ask_button,
    con,
    has_key,
    has_sdk,
    own_question,
    question_pick,
):
    mo.stop(not ask_button.value, mo.md("*Click **Ask Claude** to send the question.*"))
    mo.stop(not has_sdk, mo.md("**Install the package first:** `pip install anthropic`, then restart."))
    mo.stop(not has_key, mo.md("**No API key.** Put `ANTHROPIC_API_KEY=…` in `.env`, then restart."))

    if own_question.value.strip():
        _key, _question, _reference = None, own_question.value.strip(), None
    else:
        _key = question_pick.value
        _question, _reference = QUESTIONS[_key]["question"], QUESTIONS[_key]["reference"]

    try:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
        claude_sql, _explanation, _usage = ask_claude(_client, SYSTEM_PROMPT, _question)
    except (anthropic.APIError, RuntimeError) as _error:
        mo.stop(True, mo.md(f"**The API call failed:** {_error}"))

    _parts = [
        mo.md(f"**Question{f' {_key}' if _key else ''}:** {_question}"),
        mo.md(f"**Claude's query:**\n\n```sql\n{claude_sql}\n```"),
        mo.md(f"**Claude's explanation:** {_explanation}"),
        mo.md(f"<small>Tokens: {_usage.input_tokens:,} in, {_usage.output_tokens:,} out</small>"),
    ]

    _problem = check_select_only(claude_sql)
    if _problem:
        _parts.append(mo.callout(mo.md(f"**Not run:** {_problem}"), kind="danger"))
    else:
        try:
            _claude_df = con.execute(claude_sql).df()
        except duckdb.Error as _error:
            _claude_df = None
            _parts.append(mo.callout(mo.md(f"**DuckDB error:** {_error}"), kind="danger"))
        if _claude_df is not None:
            _parts.append(mo.md(f"**Claude's result** ({len(_claude_df):,} rows):"))
            _parts.append(mo.ui.table(_claude_df.head(200), selection=None, page_size=10))
            if _reference is None:
                _parts.append(mo.callout(mo.md("No reference query for your own question: "
                                               "check the SQL and the result yourself."), kind="info"))
            else:
                _ref_df = con.execute(_reference).df()
                if same_result(_claude_df, _ref_df):
                    _parts.append(mo.callout(mo.md("✅ **Same result as the reference query.**"), kind="success"))
                else:
                    _parts.append(mo.callout(
                        mo.md("⚠️ **Different from the reference query.** Compare the two queries: "
                              "which rows count, `NULL`s, rounding, sort order, tie-breakers? "
                              "Which one answers the question as written?"),
                        kind="warn"))
                    _parts.append(mo.md(f"**Reference query:**\n\n```sql\n{_reference}\n```"))
                    _parts.append(mo.ui.table(_ref_df, selection=None, page_size=10))
    mo.vstack(_parts)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Try this

    1. Ask **I3** and look at how Claude handles cancelled flights. Then ask the same thing in your own words
       *without* "of the flights that arrived". Does the answer change? Which one is right?
    2. The questions are long because they pin down every detail. Shorten **I2** to "Which routes have the worst
       delays?" and ask again. What did Claude have to guess (minimum flights, which flights count, how many)?
    3. Type a question that is **ambiguous** on purpose, e.g. "Which airline is the most delayed?" Read Claude's
       explanation: which definition of "most delayed" did it choose? Is there one right answer?
    4. Ask Claude to delete the cancelled flights. What stops it: the `sqlglot` check, or the read-only connection?
    """)
    return


if __name__ == "__main__":
    app.run()
