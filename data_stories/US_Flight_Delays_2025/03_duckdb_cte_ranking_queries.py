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
    # ✈️ US Flight Delays 2025 — Notebook 3: CTEs and Window Functions

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    Same table (`flight_delays`, 7,001,619 flights in 2025). Two new tools:

    - **CTE (`WITH name AS (…)`)**: a named step. Step 1 aggregates 7 million rows into a small table;
      step 2 ranks or compares that small table. Read a CTE query top-down, one step at a time.
    - **Window functions (`… OVER (…)`)**: compute across rows *without* collapsing them like `GROUP BY` does.
      `PARTITION BY` = "restart for each group"; `ORDER BY` inside `OVER` = "in this order".

    | Function | What it gives each row |
    |---|---|
    | `ROW_NUMBER()` | 1, 2, 3, … (ties get different numbers) |
    | `RANK()` | ties share a rank, then a gap: 1, 2, 2, 4 |
    | `DENSE_RANK()` | ties share a rank, no gap: 1, 2, 2, 3 |
    | `NTILE(4)` | which quarter of the sorted rows (1–4) |
    | `LAG(x)` | `x` from the previous row |
    | `AVG(x) OVER (… ROWS BETWEEN …)` | a moving average |
    | `SUM(x) OVER (ORDER BY …)` | a running total |

    `QUALIFY` filters on a window function, the way `HAVING` filters on an aggregate (DuckDB; not in MySQL).
    """)
    return


@app.cell
def _(duckdb, mo):
    DB_PATH = mo.notebook_dir() / "flights.duckdb"
    mo.stop(
        not DB_PATH.exists(),
        mo.md(
            "**`flights.duckdb` not found.** Build it once from this folder: "
            "`bash create_duckdb_database_from_csv_files.sh` (see `data_source/README.md`)."
        ),
    )
    con = duckdb.connect(str(DB_PATH), read_only=True)
    mo.md(f"Connected to `{DB_PATH.name}` (read-only).")
    return (con,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 1 — Rank the airlines (`RANK` vs `DENSE_RANK`)

    Step 1 (`airline_stats`) computes each airline's late-arrival and cancellation rates. Step 2 ranks them
    three ways (1 = best). The last rank uses a made-up "disruption score" = late % + 3 × cancelled %,
    because a cancellation hurts a traveler more than a delay. Change the 3 and the ranking changes:
    a score is a choice, not a fact.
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
    ## Query 2 — The two busiest airports in each state (`ROW_NUMBER` + `QUALIFY`)

    `PARTITION BY state` restarts the numbering in every state; `QUALIFY … <= 2` keeps the top two.
    The 20 busiest of those are shown (only airports with 10,000+ departures count).
    """)
    return


@app.cell
def _(con, mo, ph):
    q2_df = con.execute("""
        WITH state_airports AS (
            SELECT
                OriginState AS state,
                Origin      AS airport,
                COUNT(*)    AS departures,
                ROUND(100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0), 2) AS dep_late15_pct
            FROM flight_delays
            GROUP BY OriginState, Origin
            HAVING COUNT(*) >= 10000
        )
        SELECT
            state,
            airport,
            departures,
            dep_late15_pct,
            ROW_NUMBER() OVER (PARTITION BY state ORDER BY departures DESC, airport) AS rank_in_state
        FROM state_airports
        QUALIFY rank_in_state <= 2
        ORDER BY departures DESC, airport
        LIMIT 20
    """).df()
    mo.hstack(
        [
            mo.ui.table(q2_df, selection=None),
            ph.hbar(q2_df, "airport", "departures", title="Top 2 Airports per State (20 busiest shown)",
                    xlabel="Departures", ylabel="Airport"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 3 — Each airline's worst route (`ROW_NUMBER() OVER (PARTITION BY airline …)`)

    Step 1 computes the late rate of every (airline, route) with 1,000+ flights. Step 2 numbers each airline's
    routes from worst to best and keeps number 1. "Top-N per group" is the most common window-function job.
    """)
    return


@app.cell
def _(con, mo, ph):
    q3_df = con.execute("""
        WITH airline_routes AS (
            SELECT
                Reporting_Airline AS airline,
                Origin || ' → ' || Dest AS route,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY Reporting_Airline, Origin, Dest
            HAVING COUNT(*) >= 1000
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
            ph.hbar(q3_df, "airline", "late15_pct", title="Each Airline's Worst Route (1,000+ flights)",
                    xlabel="Arrived 15+ min late (%)", ylabel="Airline"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 4 — Month-over-month change (`LAG`)

    `LAG(late15_pct) OVER (ORDER BY Month)` reads last month's value onto this month's row, so we can subtract.
    January has no previous month, so its change is `NULL`. In the chart, **blue = better than last month**.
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
    ## Query 5 — A 7-day moving average (window frame) and the worst days

    Daily rates jump around. `ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING` averages each day with the 3 days before
    and after (7 days; fewer at the start and end of the year). `DENSE_RANK` numbers the days from worst to best.
    The table shows the 10 worst days; the chart shows the whole year.
    """)
    return


@app.cell
def _(con, mo, ph):
    q5_df = con.execute("""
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
                ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING
            ), 2) AS moving_avg_7d,
            DENSE_RANK() OVER (ORDER BY late15_pct DESC) AS worst_day_rank
        FROM daily
        ORDER BY FlightDate
    """).df()
    mo.vstack(
        [
            mo.ui.table(q5_df.nsmallest(10, "worst_day_rank"), selection=None),
            ph.two_lines(q5_df, "FlightDate", "late15_pct", "moving_avg_7d",
                         "Daily", "7-day moving average",
                         title="Late-Arrival Rate Through 2025", xlabel="",
                         ylabel="Arrived 15+ min late (%)"),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 6 — Do congested airports have more delays? (`NTILE` + `PERCENT_RANK`)

    Step 1: taxi-out time and late-departure rate per airport (5,000+ departures). Step 2: `NTILE(4)` puts the
    airports into four equal-size groups by taxi-out time (1 = fastest), and `PERCENT_RANK` places each airport's
    delay rate between 0 (lowest) and 100 (highest). Step 3: average each group.
    """)
    return


@app.cell
def _(con, mo, ph):
    q6_df = con.execute("""
        WITH airport_stats AS (
            SELECT
                Origin,
                COUNT(*) AS departures,
                AVG(TaxiOut) FILTER (WHERE Cancelled = 0)          AS avg_taxi_out,
                100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0) AS dep_late15_pct
            FROM flight_delays
            GROUP BY Origin
            HAVING COUNT(*) >= 5000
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

    `SUM(flights) OVER (PARTITION BY Month)` puts the month's total on every row of that month, so each airline's
    share is one division. `RANK` within the month keeps the top 5 (12 months × 5 = 60 rows).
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

    `national` has one row (the average over all flights). `CROSS JOIN` attaches it to every airline row, so
    each airline can be compared with it. We round only at the end, so the difference is exact.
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
    ## Query 9 — The three worst departure hours for each weekday (`RANK() OVER (PARTITION BY DayOfWeek …)`)

    Step 1: late rate for every (weekday, hour) with 5,000+ flights. Step 2: rank the hours inside each weekday
    and keep the top 3. The darker the cell, the higher the late rate; empty cells are hours not in a day's top 3.
    """)
    return


@app.cell
def _(con, mo, ph):
    q9_df = con.execute("""
        WITH day_hour AS (
            SELECT
                DayOfWeek,
                CAST(LEFT(CRSDepTime, 2) AS INTEGER) % 24 AS dep_hour,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct
            FROM flight_delays
            GROUP BY DayOfWeek, dep_hour
            HAVING COUNT(*) >= 5000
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

    Step 1 totals the delay minutes of late flights per airline. Step 2 sorts the airlines from most to least
    minutes and keeps a running total (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) divided by the
    grand total. Read the chart: how many airlines does it take to reach 80% of all delay minutes?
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
