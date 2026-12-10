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
    # ✈️ US Flight Delays 2025 — Notebook 2: Intermediate Queries

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    Same table as Notebook 1 (`flight_delays`, 7,001,619 flights in 2025). New SQL here:
    `FILTER` on an aggregate, `CASE WHEN` buckets, `HAVING`, `QUANTILE_CONT`, `GROUP BY` on two columns,
    text functions (`LEFT`, `||`), and arithmetic between columns.

    **Three data traps used below**

    1. **No arrival → `NULL`.** Cancelled and diverted flights have `NULL` in `ArrDelay` and `ArrDel15`.
       `AVG`/`COUNT(col)` skip `NULL`s; we still write `FILTER (WHERE Cancelled = 0 AND Diverted = 0)`
       so the reader sees which flights count.
    2. **Some cancelled flights *did* leave the gate.** 4,285 cancelled flights have a departure-delay flag
       and 693 have a taxi-out time (cancelled after pushback). For departure measures we filter
       `Cancelled = 0` so they don't count.
    3. **Delay causes exist only for late flights.** `CarrierDelay`, `WeatherDelay`, `NASDelay`,
       `SecurityDelay`, `LateAircraftDelay` are filled exactly when `ArrDel15 = 1`, and `NULL` otherwise.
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
    ## Query 1 — Each airline's delay rate and cancellation rate (`FILTER`)

    `COUNT(*) FILTER (WHERE …)` counts only the rows that pass the condition, so one query gives several
    rates side by side. Delay rate = late arrivals ÷ flights that arrived (`COUNT(ArrDel15)` counts only the
    non-`NULL` values, i.e. flights with an arrival); cancellation rate = cancelled ÷ all flights.
    In the chart, a bubble's area is the airline's number of flights: **right = more late, up = more cancelled**.
    """)
    return


@app.cell
def _(con, mo, ph):
    q1_df = con.execute("""
        SELECT
            Reporting_Airline AS airline,
            COUNT(*) AS total_flights,
            ROUND(100.0 * COUNT(*) FILTER (WHERE ArrDel15 = 1) / COUNT(ArrDel15), 2) AS late15_pct,
            ROUND(100.0 * COUNT(*) FILTER (WHERE Cancelled = 1) / COUNT(*), 2)     AS cancel_pct,
            ROUND(AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2)    AS avg_arr_delay
        FROM flight_delays
        GROUP BY Reporting_Airline
        ORDER BY late15_pct DESC, airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q1_df, selection=None),
            ph.bubble(q1_df, "late15_pct", "cancel_pct", "total_flights", "airline",
                      title="Late Arrivals vs Cancellations by Airline",
                      xlabel="Arrived 15+ min late (%)", ylabel="Cancelled (%)"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 2 — How late? Arrival delays in buckets (`CASE WHEN`)

    `CASE` turns a number into a label. The labels start with `1.`, `2.`, … so `ORDER BY` puts them in order.
    `ArrDelay` holds whole minutes, so `BETWEEN 0 AND 14` and `BETWEEN 15 AND 59` leave no gap.
    `SUM(COUNT(*)) OVER ()` is the grand total (a window function; Notebook 3 explains it), used for the share.
    """)
    return


@app.cell
def _(con, mo, ph):
    q2_df = con.execute("""
        SELECT
            CASE
                WHEN ArrDelay < -15              THEN '1. Early (16+ min)'
                WHEN ArrDelay BETWEEN -15 AND -1 THEN '2. Early (1-15 min)'
                WHEN ArrDelay BETWEEN 0 AND 14   THEN '3. On time (0-14 min)'
                WHEN ArrDelay BETWEEN 15 AND 59  THEN '4. Late (15-59 min)'
                WHEN ArrDelay BETWEEN 60 AND 179 THEN '5. Late (1-3 h)'
                ELSE                                  '6. Late (3 h+)'
            END AS delay_bucket,
            COUNT(*) AS flights,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_flights
        FROM flight_delays
        WHERE Cancelled = 0 AND Diverted = 0 AND ArrDelay IS NOT NULL
        GROUP BY delay_bucket
        ORDER BY delay_bucket
    """).df()
    mo.hstack(
        [
            mo.ui.table(q2_df, selection=None),
            ph.bar(q2_df, "delay_bucket", "flights", title="Arrival Delay Buckets",
                   xlabel="", ylabel="Flights", rotation=20),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 3 — Delays build up during the day (text → number)

    `CRSDepTime` is the scheduled departure as **text** (`'0659'`, `'1730'`, …). `LEFT(CRSDepTime, 2)` takes
    the hour, `CAST(… AS INTEGER)` makes it a number, and `% 24` turns the rare `'2400'` (midnight) into hour 0.
    Late flights push the next flight of the same plane later, so the rate climbs from 7.42% at 5 am to 33.66%
    at 8 pm. (Hours 0–3 are high too, but they have few flights.)
    """)
    return


@app.cell
def _(con, mo, ph):
    q3_df = con.execute("""
        SELECT
            CAST(LEFT(CRSDepTime, 2) AS INTEGER) % 24 AS dep_hour,
            COUNT(*) AS flights,
            ROUND(100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0), 2)          AS dep_late15_pct,
            ROUND(AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS avg_arr_delay
        FROM flight_delays
        GROUP BY dep_hour
        ORDER BY dep_hour
    """).df()
    mo.hstack(
        [
            mo.ui.table(q3_df, selection=None),
            ph.line(q3_df, "dep_hour", "dep_late15_pct",
                    title="Departures 15+ min Late, by Scheduled Hour",
                    xlabel="Scheduled departure hour (0-23)", ylabel="Late departures (%)",
                    from_zero=True),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 4 — What caused the delay minutes? (sums per cause)

    Only late flights (`ArrDel15 = 1`) have cause columns, so we filter on them; `/ 60.0` turns minutes into
    hours. "Late aircraft" means the plane arrived late from its previous flight: delays spreading through
    the day, as in Query 3. Over all airlines it is the largest cause (731,050 hours), ahead of the airline
    itself (605,440 hours).
    """)
    return


@app.cell
def _(con, mo, ph):
    q4_df = con.execute("""
        SELECT
            Reporting_Airline AS airline,
            ROUND(SUM(LateAircraftDelay) / 60.0, 0) AS late_aircraft_hrs,
            ROUND(SUM(CarrierDelay) / 60.0, 0)      AS carrier_hrs,
            ROUND(SUM(NASDelay) / 60.0, 0)          AS air_system_hrs,
            ROUND(SUM(WeatherDelay) / 60.0, 0)      AS weather_hrs,
            ROUND(SUM(SecurityDelay) / 60.0, 0)     AS security_hrs
        FROM flight_delays
        WHERE ArrDel15 = 1
        GROUP BY Reporting_Airline
        ORDER BY late_aircraft_hrs DESC, airline
    """).df()
    mo.vstack(
        [
            mo.ui.table(q4_df, selection=None),
            ph.stacked_bar_wide(
                q4_df, "airline",
                ["late_aircraft_hrs", "carrier_hrs", "air_system_hrs", "weather_hrs", "security_hrs"],
                labels=["Late aircraft", "Airline", "Air system", "Weather", "Security"],
                share=True, title="Share of Delay Hours by Cause, per Airline", xlabel="Airline",
            ),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 5 — Busy airports with the longest taxi-out (`HAVING`)

    `WHERE` filters rows *before* grouping; `HAVING` filters groups *after*. Here `HAVING COUNT(*) >= 10000`
    keeps only airports with 10,000+ departures, so a tiny airport can't top the list by chance.
    """)
    return


@app.cell
def _(con, mo, ph):
    q5_df = con.execute("""
        SELECT
            Origin,
            OriginCityName,
            COUNT(*) AS departures,
            ROUND(AVG(TaxiOut) FILTER (WHERE Cancelled = 0), 2)          AS avg_taxi_out_min,
            ROUND(100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0), 2) AS dep_late15_pct
        FROM flight_delays
        GROUP BY Origin, OriginCityName
        HAVING COUNT(*) >= 10000
        ORDER BY avg_taxi_out_min DESC, Origin
        LIMIT 15
    """).df()
    mo.hstack(
        [
            mo.ui.table(q5_df, selection=None),
            ph.hbar(q5_df, "Origin", "avg_taxi_out_min",
                    title="Longest Average Taxi-Out (10,000+ departures)",
                    xlabel="Average taxi-out (minutes)", ylabel="Airport"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 6 — Typical vs bad days: delay percentiles (`QUANTILE_CONT`)

    An average hides the tail. `QUANTILE_CONT(ArrDelay, 0.9)` is the delay that 90% of flights beat.
    The median (P50) is 0 or below for every airline: the typical flight arrives on time or early. Sorted by P90.
    """)
    return


@app.cell
def _(con, mo, ph):
    q6_df = con.execute("""
        SELECT
            Reporting_Airline AS airline,
            QUANTILE_CONT(ArrDelay, 0.25) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS p25,
            QUANTILE_CONT(ArrDelay, 0.50) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS p50,
            QUANTILE_CONT(ArrDelay, 0.75) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS p75,
            QUANTILE_CONT(ArrDelay, 0.90) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS p90,
            QUANTILE_CONT(ArrDelay, 0.99) FILTER (WHERE Cancelled = 0 AND Diverted = 0) AS p99
        FROM flight_delays
        GROUP BY Reporting_Airline
        ORDER BY p90 DESC, airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q6_df, selection=None),
            ph.quantile_ranges(q6_df, "airline", "p25", "p50", "p75", "p90",
                               title="Arrival Delay Spread by Airline (minutes)",
                               xlabel="Arrival delay (minutes; below 0 = early)"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 7 — The most often late routes (`GROUP BY` two columns + `HAVING`)

    A route is an (origin, destination) pair, so we group by both. `||` glues text together for a readable
    label. Only routes with 3,000+ flights in the year count.
    """)
    return


@app.cell
def _(con, mo, ph):
    q7_df = con.execute("""
        SELECT
            Origin || ' → ' || Dest AS route,
            COUNT(*) AS flights,
            ROUND(AVG(Distance), 0) AS distance_mi,
            ROUND(100.0 * AVG(ArrDel15) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS late15_pct,
            ROUND(AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2)         AS avg_arr_delay
        FROM flight_delays
        GROUP BY Origin, Dest
        HAVING COUNT(*) >= 3000
        ORDER BY late15_pct DESC, route
        LIMIT 15
    """).df()
    mo.hstack(
        [
            mo.ui.table(q7_df, selection=None),
            ph.hbar(q7_df, "route", "late15_pct", title="Top 15 Routes by Late-Arrival Rate (3,000+ flights)",
                    xlabel="Arrived 15+ min late (%)", ylabel="Route"),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 8 — Do pilots make up time in the air? (arithmetic between columns)

    `ArrDelay - DepDelay` is the change during the trip: **below 0 = time made up**. `CASE` groups flights by
    distance. Longer flights make up more time: from 4.03 minutes (under 500 mi) to 8.2 minutes (2,000+ mi).
    """)
    return


@app.cell
def _(con, mo, ph):
    q8_df = con.execute("""
        SELECT
            CASE
                WHEN Distance < 500  THEN '1. Short (<500 mi)'
                WHEN Distance < 1000 THEN '2. Medium (500-999 mi)'
                WHEN Distance < 2000 THEN '3. Long (1000-1999 mi)'
                ELSE                      '4. Very long (2000+ mi)'
            END AS distance_band,
            COUNT(*) AS flights,
            ROUND(AVG(DepDelay) FILTER (WHERE Cancelled = 0), 2)                         AS avg_dep_delay,
            ROUND(AVG(ArrDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2)          AS avg_arr_delay,
            ROUND(AVG(ArrDelay - DepDelay) FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS avg_change_min
        FROM flight_delays
        GROUP BY distance_band
        ORDER BY distance_band
    """).df()
    mo.hstack(
        [
            mo.ui.table(q8_df, selection=None),
            ph.bar_vs_zero(q8_df, "distance_band", "avg_change_min",
                           title="Average Delay Change in the Air (minutes)",
                           xlabel="", ylabel="Arrival minus departure delay", rotation=15),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 9 — Cancellations per month and reason (`GROUP BY` two columns)

    One row per (month, reason) that has cancellations: 41 of the 48 possible pairs.
    Weather (B) dominates January (14,327) and July (9,775); November's spike is reason C (air system, 7,623).
    """)
    return


@app.cell
def _(con, mo, ph):
    q9_df = con.execute("""
        SELECT
            Month,
            CASE CancellationCode
                WHEN 'A' THEN 'A - Airline'
                WHEN 'B' THEN 'B - Weather'
                WHEN 'C' THEN 'C - Air system'
                WHEN 'D' THEN 'D - Security'
            END AS reason,
            COUNT(*) AS cancellations
        FROM flight_delays
        WHERE Cancelled = 1
        GROUP BY Month, reason
        ORDER BY Month, reason
    """).df()
    mo.hstack(
        [
            mo.ui.table(q9_df, selection=None, page_size=12),
            ph.stacked_bar(q9_df, "Month", "reason", "cancellations",
                           title="Cancellations per Month, by Reason", xlabel="Month",
                           ylabel="Cancelled flights",
                           group_order=["B - Weather", "A - Airline", "C - Air system", "D - Security"]),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 10 — States where flights get diverted most

    `HAVING COUNT(*) >= 50000` keeps states with 50,000+ departures. A diverted flight landed somewhere else
    than planned (weather, medical emergency, …).
    """)
    return


@app.cell
def _(con, mo, ph):
    q10_df = con.execute("""
        SELECT
            OriginState,
            COUNT(*) AS departures,
            ROUND(100.0 * COUNT(*) FILTER (WHERE Diverted = 1) / COUNT(*), 3)  AS divert_pct,
            ROUND(100.0 * COUNT(*) FILTER (WHERE Cancelled = 1) / COUNT(*), 2) AS cancel_pct
        FROM flight_delays
        GROUP BY OriginState
        HAVING COUNT(*) >= 50000
        ORDER BY divert_pct DESC, OriginState
        LIMIT 12
    """).df()
    mo.hstack(
        [
            mo.ui.table(q10_df, selection=None),
            ph.hbar(q10_df, "OriginState", "divert_pct",
                    title="Top 12 States by Diversion Rate (50,000+ departures)",
                    xlabel="Diverted (%)", ylabel="Departure state"),
        ],
        widths=[1, 1],
    )
    return


if __name__ == "__main__":
    app.run()
