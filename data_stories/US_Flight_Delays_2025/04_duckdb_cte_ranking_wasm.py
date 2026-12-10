import marimo

__generated_with = "0.23.10"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import plot_helpers as ph

    return duckdb, mo, ph


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # ✈️ US Flight Delays 2025 — Notebook 4: CTEs and Window Functions, Interactive

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    The same 10 queries as Notebook 3, with **sliders** for the thresholds and windows. Move a slider and marimo
    re-runs only the query that uses it. With the default slider values and the full database, every result is
    the same as in Notebook 3.

    **Data source.** Pick one in the first control:

    - **`flights.duckdb`** — the full table (7,001,619 flights). Build it first (see `data_source/README.md`).
    - **A Parquet file or URL** — any file with the same 40 columns. A repeatable 1% sample (70,016 flights,
      about 2.4 MB) is small enough for a browser (WASM) version of this notebook. Make it once with:

    ```sql
    -- duckdb flights.duckdb
    COPY (SELECT * FROM flight_delays USING SAMPLE reservoir(1%) REPEATABLE (42))
    TO 'flights_sample.parquet';
    ```

    On a 1% sample, lower the "minimum flights" sliders about 100×, or the `HAVING` filters remove every group.
    """)
    return


@app.cell
def _(mo):
    source = mo.ui.dropdown(
        options={
            "Full database (flights.duckdb)": "duckdb",
            "Parquet file or URL (below)": "parquet",
        },
        value="Full database (flights.duckdb)",
        label="Data source",
    )
    parquet_path = mo.ui.text(
        value="flights_sample.parquet",
        label="Parquet file or https:// URL",
        full_width=True,
    )
    mo.vstack([source, parquet_path])
    return parquet_path, source


@app.cell
def _(duckdb, mo, parquet_path, source):
    if source.value == "duckdb":
        _db = mo.notebook_dir() / "flights.duckdb"
        mo.stop(
            not _db.exists(),
            mo.md("**`flights.duckdb` not found.** Build it with "
                  "`bash create_duckdb_database_from_csv_files.sh`, or choose a Parquet file."),
        )
        con = duckdb.connect(str(_db), read_only=True)
        _where = f"`{_db.name}` (read-only)"
    else:
        _path = parquet_path.value.strip()
        if not _path.startswith(("http://", "https://")):
            _path = str(mo.notebook_dir() / _path)
        con = duckdb.connect()  # in-memory; the view reads the Parquet file
        try:
            _quoted = _path.replace("'", "''")
            con.execute(f"CREATE VIEW flight_delays AS SELECT * FROM read_parquet('{_quoted}')")
            con.execute("SELECT COUNT(*) FROM flight_delays").fetchall()
        except duckdb.Error as _exc:
            mo.stop(True, mo.md(f"**Could not read `{_path}`:** {_exc}"))
        _where = f"`{parquet_path.value.strip()}`"

    _rows = con.execute("SELECT COUNT(*) FROM flight_delays").fetchall()[0][0]
    mo.md(f"**Data:** {_where} — **{_rows:,}** flights.")
    return (con,)


@app.cell
def _(mo):
    min_airport_departures = mo.ui.slider(100, 20000, step=100, value=10000, show_value=True,
                                          label="Query 2: minimum departures per airport")
    top_n_per_state = mo.ui.slider(1, 5, value=2, show_value=True, label="Query 2: airports per state")
    min_route_flights = mo.ui.slider(10, 3000, step=10, value=1000, show_value=True,
                                     label="Query 3: minimum flights per route")
    window_days = mo.ui.slider(3, 21, step=2, value=7, show_value=True,
                               label="Query 5: moving-average window (days)")
    min_quartile_departures = mo.ui.slider(50, 10000, step=50, value=5000, show_value=True,
                                           label="Query 6: minimum departures per airport")
    min_hour_flights = mo.ui.slider(10, 10000, step=10, value=5000, show_value=True,
                                    label="Query 9: minimum flights per weekday-hour")
    mo.vstack(
        [
            mo.md("### Controls (defaults = Notebook 3)"),
            mo.hstack([min_airport_departures, top_n_per_state, min_route_flights], justify="start"),
            mo.hstack([window_days, min_quartile_departures, min_hour_flights], justify="start"),
        ]
    )
    return (
        min_airport_departures,
        min_hour_flights,
        min_quartile_departures,
        min_route_flights,
        top_n_per_state,
        window_days,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 1 — Rank the airlines (`RANK` vs `DENSE_RANK`)

    Disruption score = late % + 3 × cancelled % (1 = best). No slider: this query has no threshold.
    """)
    return


@app.cell
def _(con, mo, ph):
    q1_df = con.execute("""
        WITH airline_stats AS (
            SELECT
                Reporting_Airline AS airline,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct,
                ROUND(100.0 * AVG(Cancelled), 2) AS cancel_pct
            FROM flight_delays
            GROUP BY Reporting_Airline
        )
        SELECT
            airline,
            flights,
            late15_pct,
            cancel_pct,
            RANK()       OVER (ORDER BY late15_pct)                    AS late_rank,
            DENSE_RANK() OVER (ORDER BY cancel_pct)                    AS cancel_dense_rank,
            RANK()       OVER (ORDER BY late15_pct + 3.0 * cancel_pct) AS disruption_rank
        FROM airline_stats
        ORDER BY disruption_rank, airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q1_df, selection=None),
            ph.hbar(q1_df, "airline", "late15_pct",
                    title="Late-Arrival Rate, Airlines in Disruption-Rank Order (best on top)",
                    xlabel="Arrived 15+ min late (%)", ylabel="Airline"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 2 — The busiest airports in each state (`ROW_NUMBER` + `QUALIFY`)

    Both sliders go into the SQL: the `HAVING` threshold and the `QUALIFY` cut-off. The 20 busiest are shown.
    """)
    return


@app.cell
def _(con, min_airport_departures, mo, ph, top_n_per_state):
    q2_df = con.execute(f"""
        WITH state_airports AS (
            SELECT
                OriginState AS state,
                Origin      AS airport,
                COUNT(*)    AS departures,
                ROUND(100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0), 2) AS dep_late15_pct
            FROM flight_delays
            GROUP BY OriginState, Origin
            HAVING COUNT(*) >= {int(min_airport_departures.value)}
        )
        SELECT
            state,
            airport,
            departures,
            dep_late15_pct,
            ROW_NUMBER() OVER (PARTITION BY state ORDER BY departures DESC, airport) AS rank_in_state
        FROM state_airports
        QUALIFY rank_in_state <= {int(top_n_per_state.value)}
        ORDER BY departures DESC, airport
        LIMIT 20
    """).df()
    mo.hstack(
        [
            mo.ui.table(q2_df, selection=None),
            ph.hbar(q2_df, "airport", "departures",
                    title=f"Top {top_n_per_state.value} Airports per State (20 busiest shown)",
                    xlabel="Departures", ylabel="Airport"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 3 — Each airline's worst route (`ROW_NUMBER() OVER (PARTITION BY airline …)`)

    Lower the minimum and small routes with extreme rates take over: that is why the threshold matters.
    """)
    return


@app.cell
def _(con, min_route_flights, mo, ph):
    q3_df = con.execute(f"""
        WITH airline_routes AS (
            SELECT
                Reporting_Airline AS airline,
                Origin || ' → ' || Dest AS route,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY Reporting_Airline, Origin, Dest
            HAVING COUNT(*) >= {int(min_route_flights.value)}
        )
        SELECT
            airline,
            route,
            flights,
            late15_pct,
            ROW_NUMBER() OVER (PARTITION BY airline ORDER BY late15_pct DESC, route) AS worst_route_rank
        FROM airline_routes
        QUALIFY worst_route_rank = 1
        ORDER BY late15_pct DESC, airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q3_df, selection=None),
            ph.hbar(q3_df, "airline", "late15_pct",
                    title=f"Each Airline's Worst Route ({min_route_flights.value:,}+ flights)",
                    xlabel="Arrived 15+ min late (%)", ylabel="Airline"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 4 — Month-over-month change (`LAG`)

    **Blue = better than the previous month.**
    """)
    return


@app.cell
def _(con, mo, ph):
    q4_df = con.execute("""
        WITH monthly AS (
            SELECT
                Month,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY Month
        )
        SELECT
            Month,
            flights,
            late15_pct,
            LAG(late15_pct) OVER (ORDER BY Month)                        AS prev_month_pct,
            ROUND(late15_pct - LAG(late15_pct) OVER (ORDER BY Month), 2) AS change_pts
        FROM monthly
        ORDER BY Month
    """).df()
    mo.hstack(
        [
            mo.ui.table(q4_df, selection=None),
            ph.bar_vs_zero(q4_df.dropna(subset=["change_pts"]), "Month", "change_pts",
                           title="Change in Late-Arrival Rate vs Previous Month",
                           xlabel="Month", ylabel="Percentage points"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 5 — A moving average with an adjustable window (window frame)

    The slider sets the window: `ROWS BETWEEN k PRECEDING AND k FOLLOWING` with k = (window − 1) / 2.
    A wider window gives a smoother line.
    """)
    return


@app.cell
def _(con, mo, ph, window_days):
    _k = int(window_days.value) // 2
    q5_df = con.execute(f"""
        WITH daily AS (
            SELECT
                FlightDate,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY FlightDate
        )
        SELECT
            FlightDate,
            flights,
            late15_pct,
            ROUND(AVG(late15_pct) OVER (
                ORDER BY FlightDate
                ROWS BETWEEN {_k} PRECEDING AND {_k} FOLLOWING
            ), 2) AS moving_avg,
            DENSE_RANK() OVER (ORDER BY late15_pct DESC) AS worst_day_rank
        FROM daily
        ORDER BY FlightDate
    """).df()
    mo.vstack(
        [
            mo.ui.table(q5_df.nsmallest(10, "worst_day_rank"), selection=None),
            ph.two_lines(q5_df, "FlightDate", "late15_pct", "moving_avg",
                         "Daily", f"{window_days.value}-day moving average",
                         title="Late-Arrival Rate Through 2025", xlabel="",
                         ylabel="Arrived 15+ min late (%)"),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 6 — Do congested airports have more delays? (`NTILE` + `PERCENT_RANK`)
    """)
    return


@app.cell
def _(con, min_quartile_departures, mo, ph):
    q6_df = con.execute(f"""
        WITH airport_stats AS (
            SELECT
                Origin,
                COUNT(*) AS departures,
                AVG(TaxiOut) FILTER (WHERE Cancelled = 0)          AS avg_taxi_out,
                100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0) AS dep_late15_pct
            FROM flight_delays
            GROUP BY Origin
            HAVING COUNT(*) >= {int(min_quartile_departures.value)}
        ),
        grouped AS (
            SELECT
                *,
                NTILE(4) OVER (ORDER BY avg_taxi_out, Origin)          AS taxi_quartile,
                100.0 * PERCENT_RANK() OVER (ORDER BY dep_late15_pct) AS delay_percentile
            FROM airport_stats
        )
        SELECT
            taxi_quartile,
            COUNT(*)                         AS airports,
            ROUND(AVG(avg_taxi_out), 2)      AS avg_taxi_out_min,
            ROUND(AVG(dep_late15_pct), 2)    AS avg_dep_late15_pct,
            ROUND(AVG(delay_percentile), 1)  AS avg_delay_percentile
        FROM grouped
        GROUP BY taxi_quartile
        ORDER BY taxi_quartile
    """).df()
    mo.hstack(
        [
            mo.ui.table(q6_df, selection=None),
            ph.bar(q6_df, "taxi_quartile", "avg_dep_late15_pct",
                   title="Late Departures by Taxi-Out Quartile",
                   xlabel="Taxi-out quartile (1 = fastest, 4 = most congested)",
                   ylabel="Departures 15+ min late (%)"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 7 — Market share per month (`SUM() OVER (PARTITION BY …)`)
    """)
    return


@app.cell
def _(con, mo, ph):
    q7_df = con.execute("""
        WITH monthly_airline AS (
            SELECT
                Month,
                Reporting_Airline AS airline,
                COUNT(*) AS flights
            FROM flight_delays
            GROUP BY Month, Reporting_Airline
        )
        SELECT
            Month,
            airline,
            flights,
            ROUND(100.0 * flights / SUM(flights) OVER (PARTITION BY Month), 2) AS share_pct,
            RANK() OVER (PARTITION BY Month ORDER BY flights DESC)              AS rank_in_month
        FROM monthly_airline
        QUALIFY rank_in_month <= 5
        ORDER BY Month, rank_in_month
    """).df()
    mo.hstack(
        [
            mo.ui.table(q7_df, selection=None, page_size=10),
            ph.multi_line(q7_df, "Month", "airline", "share_pct",
                          title="Top 5 Airlines: Share of the Month's Flights",
                          xlabel="Month", ylabel="Share of flights (%)"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 8 — Each airline vs the national average (`CROSS JOIN` a one-row CTE)

    **Blue = better than the national average.**
    """)
    return


@app.cell
def _(con, mo, ph):
    q8_df = con.execute("""
        WITH national AS (
            SELECT AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS nat_avg_delay
            FROM flight_delays
        ),
        airline_avg AS (
            SELECT
                Reporting_Airline AS airline,
                AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS avg_delay
            FROM flight_delays
            GROUP BY Reporting_Airline
        )
        SELECT
            a.airline,
            ROUND(a.avg_delay, 2)                   AS airline_avg_min,
            ROUND(n.nat_avg_delay, 2)               AS national_avg_min,
            ROUND(a.avg_delay - n.nat_avg_delay, 2) AS diff_min,
            DENSE_RANK() OVER (ORDER BY a.avg_delay) AS rank_best_first
        FROM airline_avg AS a
        CROSS JOIN national AS n
        ORDER BY rank_best_first, a.airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q8_df, selection=None),
            ph.hbar_vs_zero(q8_df, "airline", "diff_min",
                            title="Average Arrival Delay minus National Average",
                            xlabel="Minutes (below 0 = better)", ylabel="Airline"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 9 — The three worst departure hours for each weekday
    """)
    return


@app.cell
def _(con, min_hour_flights, mo, ph):
    q9_df = con.execute(f"""
        WITH day_hour AS (
            SELECT
                DayOfWeek,
                CAST(LEFT(CRSDepTime, 2) AS INTEGER) % 24 AS dep_hour,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY DayOfWeek, dep_hour
            HAVING COUNT(*) >= {int(min_hour_flights.value)}
        )
        SELECT
            DayOfWeek,
            dep_hour,
            flights,
            late15_pct,
            RANK() OVER (PARTITION BY DayOfWeek ORDER BY late15_pct DESC) AS hour_rank
        FROM day_hour
        QUALIFY hour_rank <= 3
        ORDER BY DayOfWeek, hour_rank
    """).df()
    mo.hstack(
        [
            mo.ui.table(q9_df, selection=None),
            ph.heatmap(q9_df, "DayOfWeek", "dep_hour", "late15_pct",
                       title="Top 3 Worst Departure Hours per Weekday",
                       xlabel="Scheduled departure hour", ylabel="",
                       row_labels={1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"},
                       cbar_label="Arrived 15+ min late (%)", figsize=(6, 3.6)),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 10 — Which airlines account for most delay minutes? (running `SUM` = Pareto)
    """)
    return


@app.cell
def _(con, mo, ph):
    q10_df = con.execute("""
        WITH airline_minutes AS (
            SELECT
                Reporting_Airline AS airline,
                SUM(ArrDelayMinutes) FILTER (WHERE ArrDel15 = 1) AS delay_minutes
            FROM flight_delays
            GROUP BY Reporting_Airline
        )
        SELECT
            ROW_NUMBER() OVER (ORDER BY delay_minutes DESC, airline) AS delay_rank,
            airline,
            ROUND(delay_minutes / 1e6, 2) AS delay_million_min,
            ROUND(100.0 * SUM(delay_minutes) OVER (
                      ORDER BY delay_minutes DESC, airline
                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                  ) / SUM(delay_minutes) OVER (), 2) AS cumulative_pct
        FROM airline_minutes
        ORDER BY delay_rank
    """).df()
    mo.hstack(
        [
            mo.ui.table(q10_df, selection=None),
            ph.cumulative_share(q10_df, "airline", "cumulative_pct",
                                title="Cumulative Share of All Delay Minutes",
                                xlabel="Airlines, most delay minutes first",
                                ylabel="Cumulative share (%)"),
        ],
        widths=[1, 1],
    )
    return


if __name__ == "__main__":
    app.run()
