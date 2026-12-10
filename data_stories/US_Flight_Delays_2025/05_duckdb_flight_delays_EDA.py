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
    # ✈️ US Flight Delays 2025 — Notebook 5: Exploratory Data Analysis (EDA)

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    A guided tour of the whole table (`flight_delays`, 7,001,619 flights, 40 columns). DuckDB does all the heavy
    work (aggregates, windows, percentiles, binning); only small summaries come back to Python for the charts
    (`plot_helpers.py`).

    **How to use it:** section 1 describes the whole table. Then pick dates and airlines in section 2: every
    later query adds that filter to its `WHERE` clause, and marimo re-runs them all.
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

    # DuckDB 2.0: use fetchall() and take the first row (not fetchone())
    first_date, last_date, total_rows = con.execute("""
        SELECT MIN(FlightDate), MAX(FlightDate), COUNT(*)
        FROM flight_delays
    """).fetchall()[0]
    airlines = [row[0] for row in con.execute("""
        SELECT DISTINCT Reporting_Airline
        FROM flight_delays
        ORDER BY Reporting_Airline
    """).fetchall()]

    mo.md(
        f"Connected to `{DB_PATH.name}` (read-only): **{total_rows:,}** flights, "
        f"**{first_date}** to **{last_date}**, {len(airlines)} airlines."
    )
    return airlines, con, first_date, last_date


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Data quality: what is missing? (`SUMMARIZE`)

    `SUMMARIZE` profiles every column in one statement: type, min, max, distinct values (approximate),
    and `null_percentage`. The `NULL`s are not errors; each one has a reason:

    - `CancellationCode` (98.53% `NULL`): filled only for cancelled flights.
    - The five delay-cause columns (78.08%): filled only for flights 15+ minutes late (`ArrDel15 = 1`).
    - Arrival columns such as `ArrDelay`, `ArrDel15`, `AirTime` (1.74%): cancelled and diverted flights never arrived.
    """)
    return


@app.cell
def _(con, mo, ph):
    summary_df = con.execute("SUMMARIZE SELECT * FROM flight_delays").df()
    mo.vstack(
        [
            ph.null_profile(summary_df, "column_name", "null_percentage",
                            title="NULL Values per Column (whole table)"),
            mo.accordion({"Full SUMMARIZE result (40 columns)": mo.ui.table(summary_df, selection=None)}),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Pick a slice
    """)
    return


@app.cell
def _(airlines, first_date, last_date, mo):
    date_range = mo.ui.date_range(
        start=first_date, stop=last_date, value=(first_date, last_date), label="Flight dates"
    )
    airline_pick = mo.ui.multiselect(options=airlines, value=[], label="Airlines (empty = all)")
    min_flights = mo.ui.slider(
        start=500, stop=50000, step=500, value=5000, show_value=True,
        label="Section 7: minimum flights per airport / route",
    )
    mo.hstack([date_range, airline_pick, min_flights], justify="start", gap=2)
    return airline_pick, date_range, min_flights


@app.cell
def _(airline_pick, date_range, mo):
    # Build the WHERE clause every later query uses. The airline codes come from the
    # database itself (the multiselect options), so quoting them like this is safe.
    _start, _end = date_range.value
    _conditions = [f"FlightDate BETWEEN DATE '{_start}' AND DATE '{_end}'"]
    if airline_pick.value:
        _codes = ", ".join(f"'{code}'" for code in airline_pick.value)
        _conditions.append(f"Reporting_Airline IN ({_codes})")
    where_sql = "WHERE " + " AND ".join(_conditions)
    mo.md(f"Every query below adds: `{where_sql}`")
    return (where_sql,)


@app.cell
def _(con, mo, where_sql):
    (total, cancelled, diverted, arrived, late15,
     avg_arr, median_arr) = con.execute(f"""
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE Cancelled = 1),
            COUNT(*) FILTER (WHERE Diverted = 1),
            COUNT(ArrDel15),
            COUNT(*) FILTER (WHERE ArrDel15 = 1),
            ROUND(AVG(ArrDelay), 2),
            MEDIAN(ArrDelay)
        FROM flight_delays
        {where_sql}
    """).fetchall()[0]
    mo.stop(total == 0, mo.md("**No flights match this slice.** Widen the dates or the airlines."))

    mo.hstack(
        [
            mo.stat(label="Flights", value=f"{total:,}"),
            mo.stat(label="Arrived 15+ min late", value=f"{100 * late15 / arrived:.2f}%",
                    caption=f"{late15:,} of {arrived:,} that arrived"),
            mo.stat(label="Cancelled", value=f"{100 * cancelled / total:.2f}%", caption=f"{cancelled:,} flights"),
            mo.stat(label="Diverted", value=f"{100 * diverted / total:.2f}%", caption=f"{diverted:,} flights"),
            mo.stat(label="Arrival delay: average / median", value=f"{avg_arr} / {median_arr:g} min"),
        ],
        widths="equal",
        gap=1,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. When: day by day, weekday by hour

    The daily late rate with a 7-day moving average (window frame), then the same days as a calendar
    (month × day of month): dark cells are bad days.
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    daily_df = con.execute(f"""
        WITH daily AS (
            SELECT
                FlightDate,
                Month,
                DayofMonth,
                COUNT(*) AS flights,
                ROUND(100.0 * AVG(ArrDel15), 2) AS late15_pct,
                ROUND(100.0 * AVG(Cancelled), 2) AS cancel_pct
            FROM flight_delays
            {where_sql}
            GROUP BY FlightDate, Month, DayofMonth
        )
        SELECT
            *,
            ROUND(AVG(late15_pct) OVER (
                ORDER BY FlightDate ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING
            ), 2) AS moving_avg_7d
        FROM daily
        ORDER BY FlightDate
    """).df()
    mo.vstack(
        [
            ph.two_lines(daily_df, "FlightDate", "late15_pct", "moving_avg_7d",
                         "Daily", "7-day moving average",
                         title="Late-Arrival Rate per Day", xlabel="",
                         ylabel="Arrived 15+ min late (%)"),
            ph.heatmap(daily_df, "Month", "DayofMonth", "late15_pct",
                       title="Calendar: Late-Arrival Rate by Month and Day",
                       xlabel="Day of month", ylabel="Month",
                       cbar_label="Arrived 15+ min late (%)"),
        ]
    )
    return


@app.cell
def _(con, mo, ph, where_sql):
    day_hour_df = con.execute(f"""
        SELECT
            DayOfWeek,
            CAST(LEFT(CRSDepTime, 2) AS INTEGER) % 24 AS dep_hour,
            COUNT(*) AS flights,
            ROUND(100.0 * AVG(ArrDel15), 2) AS late15_pct
        FROM flight_delays
        {where_sql}
        GROUP BY DayOfWeek, dep_hour
        ORDER BY DayOfWeek, dep_hour
    """).df()
    hour_df = con.execute(f"""
        SELECT
            CAST(LEFT(CRSDepTime, 2) AS INTEGER) % 24 AS dep_hour,
            COUNT(*) AS flights
        FROM flight_delays
        {where_sql}
        GROUP BY dep_hour
        ORDER BY dep_hour
    """).df()
    mo.hstack(
        [
            ph.heatmap(day_hour_df, "DayOfWeek", "dep_hour", "late15_pct",
                       title="Late-Arrival Rate by Weekday and Scheduled Hour",
                       xlabel="Scheduled departure hour", ylabel="",
                       row_labels={1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"},
                       cbar_label="Arrived 15+ min late (%)", figsize=(8, 3.6)),
            ph.bar(hour_df, "dep_hour", "flights", title="Scheduled Departures per Hour",
                   xlabel="Scheduled departure hour", ylabel="Flights", figsize=(7, 3.6)),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Airlines: rates, spread, and causes

    Left: late rate vs cancellation rate (bubble area = flights). Right: the spread of arrival delays
    (`QUANTILE_CONT`): box = middle half of flights, tick = median, dot = P90.
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    airline_df = con.execute(f"""
        SELECT
            Reporting_Airline AS airline,
            COUNT(*) AS flights,
            ROUND(100.0 * AVG(ArrDel15), 2)  AS late15_pct,
            ROUND(100.0 * AVG(Cancelled), 2) AS cancel_pct,
            ROUND(AVG(ArrDelay), 2)          AS avg_arr_delay,
            QUANTILE_CONT(ArrDelay, 0.25)    AS p25,
            QUANTILE_CONT(ArrDelay, 0.50)    AS p50,
            QUANTILE_CONT(ArrDelay, 0.75)    AS p75,
            QUANTILE_CONT(ArrDelay, 0.90)    AS p90
        FROM flight_delays
        {where_sql}
        GROUP BY Reporting_Airline
        ORDER BY p90 DESC, airline
    """).df()
    mo.vstack(
        [
            mo.hstack(
                [
                    ph.bubble(airline_df, "late15_pct", "cancel_pct", "flights", "airline",
                              title="Late Arrivals vs Cancellations",
                              xlabel="Arrived 15+ min late (%)", ylabel="Cancelled (%)"),
                    ph.quantile_ranges(airline_df, "airline", "p25", "p50", "p75", "p90",
                                       title="Arrival Delay Spread (sorted by P90)",
                                       xlabel="Arrival delay (minutes; below 0 = early)"),
                ],
                widths=[1, 1],
            ),
            mo.accordion({"Airline table": mo.ui.table(airline_df, selection=None)}),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    `UNPIVOT` turns the five cause columns into rows (one row per airline and cause), the shape a stacked
    chart needs. Each bar is 100% of that airline's delay minutes. ("Carrier" = the airline's own fault. The
    column can't be called `"Airline"`: SQL names are case-insensitive, so it would clash with `airline`.)
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    cause_df = con.execute(f"""
        WITH totals AS (
            SELECT
                Reporting_Airline       AS airline,
                SUM(LateAircraftDelay)  AS "Late aircraft",
                SUM(CarrierDelay)       AS "Carrier",
                SUM(NASDelay)           AS "Air system",
                SUM(WeatherDelay)       AS "Weather",
                SUM(SecurityDelay)      AS "Security"
            FROM flight_delays
            {where_sql} AND ArrDel15 = 1
            GROUP BY Reporting_Airline
        )
        UNPIVOT totals
        ON "Late aircraft", "Carrier", "Air system", "Weather", "Security"
        INTO NAME cause VALUE delay_minutes
        ORDER BY airline
    """).df()
    ph.stacked_bar(cause_df, "airline", "cause", "delay_minutes", share=True,
                   group_order=["Late aircraft", "Carrier", "Air system", "Weather", "Security"],
                   title="Share of Delay Minutes by Cause, per Airline", xlabel="Airline",
                   figsize=(10, 3.8))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Departure delay vs arrival delay, and time on the ground

    Left: a 2-D histogram binned in SQL (`FLOOR(delay / 15) * 15`, clipped to −30 … 180 with `LEAST`/`GREATEST`):
    almost all flights sit on the diagonal, because a late departure means a late arrival. The color scale is
    logarithmic. Right: average taxi-out (gate → runway) and taxi-in (runway → gate) per airline.
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    joint_df = con.execute(f"""
        SELECT
            LEAST(GREATEST(CAST(FLOOR(DepDelay / 15) * 15 AS INTEGER), -30), 180) AS dep_bin,
            LEAST(GREATEST(CAST(FLOOR(ArrDelay / 15) * 15 AS INTEGER), -30), 180) AS arr_bin,
            COUNT(*) AS flights
        FROM flight_delays
        {where_sql} AND Cancelled = 0 AND Diverted = 0 AND ArrDelay IS NOT NULL
        GROUP BY dep_bin, arr_bin
    """).df()
    taxi_df = con.execute(f"""
        SELECT
            Reporting_Airline AS airline,
            ROUND(AVG(TaxiOut) FILTER (WHERE Cancelled = 0), 2)                AS avg_taxi_out,
            ROUND(AVG(TaxiIn)  FILTER (WHERE Cancelled = 0 AND Diverted = 0), 2) AS avg_taxi_in
        FROM flight_delays
        {where_sql}
        GROUP BY Reporting_Airline
        ORDER BY avg_taxi_out DESC, airline
    """).df()
    mo.hstack(
        [
            ph.heatmap(joint_df, "arr_bin", "dep_bin", "flights", log=True, rows_up=True,
                       title="Flights by Departure and Arrival Delay (15-min bins)",
                       xlabel="Departure delay bin (min)", ylabel="Arrival delay bin (min)",
                       cbar_label="Flights (log scale)", figsize=(7, 4.4)),
            ph.grouped_bar(taxi_df, "airline", ["avg_taxi_out", "avg_taxi_in"],
                           labels=["Taxi-out", "Taxi-in"], title="Average Taxi Time per Airline",
                           xlabel="Airline", ylabel="Minutes", figsize=(7, 4.4)),
        ],
        widths=[1, 1],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Cancellations and delay severity
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    cancel_df = con.execute(f"""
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
        {where_sql} AND Cancelled = 1
        GROUP BY Month, reason
        ORDER BY Month, reason
    """).df()
    severity_df = con.execute(f"""
        SELECT
            CASE
                WHEN ArrDelay < -15              THEN '1. Early 16+'
                WHEN ArrDelay BETWEEN -15 AND -1 THEN '2. Early 1-15'
                WHEN ArrDelay BETWEEN 0 AND 14   THEN '3. On time'
                WHEN ArrDelay BETWEEN 15 AND 29  THEN '4. Late 15-29'
                WHEN ArrDelay BETWEEN 30 AND 59  THEN '5. Late 30-59'
                WHEN ArrDelay BETWEEN 60 AND 119 THEN '6. Late 1-2 h'
                ELSE                                  '7. Late 2 h+'
            END AS delay_bucket,
            COUNT(*) AS flights,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_flights
        FROM flight_delays
        {where_sql} AND ArrDelay IS NOT NULL
        GROUP BY delay_bucket
        ORDER BY delay_bucket
    """).df()
    _charts = [
        ph.bar(severity_df, "delay_bucket", "flights", title="Arrival Delay Buckets (minutes)",
               xlabel="", ylabel="Flights", rotation=20),
    ]
    if len(cancel_df):
        _charts.insert(0, ph.stacked_bar(
            cancel_df, "Month", "reason", "cancellations",
            group_order=["B - Weather", "A - Airline", "C - Air system", "D - Security"],
            title="Cancellations per Month, by Reason", xlabel="Month", ylabel="Cancelled flights"))
    mo.hstack(_charts, widths="equal")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. The worst airports and routes (top 25, minimum set by the slider)
    """)
    return


@app.cell
def _(con, min_flights, mo, ph, where_sql):
    _min = int(min_flights.value)
    airports_df = con.execute(f"""
        SELECT
            Origin,
            OriginCityName,
            COUNT(*) AS departures,
            ROUND(100.0 * AVG(DepDel15) FILTER (WHERE Cancelled = 0), 2) AS dep_late15_pct,
            ROUND(100.0 * AVG(Cancelled), 2)                             AS cancel_pct,
            ROUND(AVG(TaxiOut) FILTER (WHERE Cancelled = 0), 1)          AS avg_taxi_out_min
        FROM flight_delays
        {where_sql}
        GROUP BY Origin, OriginCityName
        HAVING COUNT(*) >= {_min}
        ORDER BY dep_late15_pct DESC, Origin
        LIMIT 25
    """).df()
    routes_df = con.execute(f"""
        SELECT
            Origin || ' → ' || Dest AS route,
            COUNT(*) AS flights,
            ROUND(AVG(Distance), 0) AS distance_mi,
            ROUND(100.0 * AVG(ArrDel15), 2) AS late15_pct,
            ROUND(AVG(ActualElapsedTime - CRSElapsedTime), 2) AS vs_schedule_min
        FROM flight_delays
        {where_sql}
        GROUP BY Origin, Dest
        HAVING COUNT(*) >= {_min}
        ORDER BY late15_pct DESC, route
        LIMIT 25
    """).df()
    mo.vstack(
        [
            mo.hstack(
                [
                    ph.hbar(airports_df, "Origin", "dep_late15_pct",
                            title=f"Airports: Departures 15+ min Late ({_min:,}+ departures)",
                            xlabel="Late departures (%)", ylabel="Airport", figsize=(7, 6)),
                    ph.hbar(routes_df, "route", "late15_pct",
                            title=f"Routes: Arrivals 15+ min Late ({_min:,}+ flights)",
                            xlabel="Late arrivals (%)", ylabel="Route", figsize=(7, 6)),
                ],
                widths=[1, 1],
            ),
            mo.accordion(
                {
                    "Airport table": mo.ui.table(airports_df, selection=None),
                    "Route table (vs_schedule_min: actual minus scheduled trip time; below 0 = faster)":
                        mo.ui.table(routes_df, selection=None),
                }
            ),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8. Distance: departure delay vs arrival delay

    For each distance band: the average departure delay (orange) and arrival delay (blue). The gap is the
    time made up in the air, and it grows with distance.
    """)
    return


@app.cell
def _(con, mo, ph, where_sql):
    distance_df = con.execute(f"""
        SELECT
            CASE
                WHEN Distance < 250  THEN '1. <250 mi'
                WHEN Distance < 500  THEN '2. 250-499 mi'
                WHEN Distance < 1000 THEN '3. 500-999 mi'
                WHEN Distance < 1500 THEN '4. 1000-1499 mi'
                WHEN Distance < 2500 THEN '5. 1500-2499 mi'
                ELSE                      '6. 2500+ mi'
            END AS distance_band,
            COUNT(*) AS flights,
            ROUND(AVG(DepDelay) FILTER (WHERE ArrDelay IS NOT NULL), 2) AS avg_dep_delay,
            ROUND(AVG(ArrDelay), 2)                                     AS avg_arr_delay,
            ROUND(AVG(ArrDelay - DepDelay), 2)                          AS made_up_min
        FROM flight_delays
        {where_sql}
        GROUP BY distance_band
        ORDER BY distance_band
    """).df()
    mo.hstack(
        [
            mo.ui.table(distance_df, selection=None),
            ph.dumbbell(distance_df, "distance_band", "avg_dep_delay", "avg_arr_delay",
                        "Departure delay", "Arrival delay",
                        title="Average Delay by Distance (flights that arrived)",
                        xlabel="", ylabel="Minutes", rotation=15),
        ],
        widths=[1, 1],
    )
    return


if __name__ == "__main__":
    app.run()
