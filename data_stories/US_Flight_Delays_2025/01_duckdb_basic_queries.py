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
    # ✈️ US Flight Delays 2025 — Notebook 1: Basic Queries

    ## MSIS-2402 — Database Management Systems: Fundamentals of SQL

    Every domestic flight reported by US airlines in 2025: **7,001,619 rows**, 40 columns, one table
    (`flight_delays`, built from 12 monthly CSV files; see `data_source/README.md`).

    **SQL in this notebook:** `SELECT`, `WHERE`, `DISTINCT`, `ORDER BY`, `LIMIT`, `COUNT` / `AVG` / `MIN` / `MAX`,
    and `GROUP BY` on one column. Every query runs in DuckDB; only its small result comes back to Python.
    Charts come from `plot_helpers.py`, so each cell shows just the SQL, the result, and one chart call.

    **Columns you will meet most:**

    | Column | Meaning |
    |---|---|
    | `FlightDate`, `Month`, `Quarter`, `DayOfWeek` | when (`DayOfWeek`: 1 = Monday … 7 = Sunday) |
    | `Reporting_Airline` | 2-letter airline code (`WN` Southwest, `DL` Delta, `AA` American, `UA` United, …) |
    | `Origin`, `Dest` | 3-letter airport codes |
    | `DepDelay`, `ArrDelay` | minutes late (negative = early) |
    | `ArrDel15` | 1 if the flight arrived 15+ minutes late, else 0 |
    | `Cancelled`, `Diverted` | 1 = yes, 0 = no |
    | `Distance` | miles |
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
    # read_only=True: the notebooks only read, and several can be open at once
    con = duckdb.connect(str(DB_PATH), read_only=True)
    mo.md(f"Connected to `{DB_PATH.name}` (read-only).")
    return (con,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 1 — How big is the table, and which dates does it cover?

    `COUNT(*)` counts rows; `COUNT(DISTINCT col)` counts different values.
    """)
    return


@app.cell
def _(con, mo):
    q1_df = con.execute("""
        SELECT
            COUNT(*)                          AS total_flights,
            MIN(FlightDate)                   AS first_date,
            MAX(FlightDate)                   AS last_date,
            COUNT(DISTINCT Reporting_Airline) AS airlines,
            COUNT(DISTINCT Origin)            AS origin_airports
        FROM flight_delays
    """).df()
    mo.ui.table(q1_df, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 2 — Look at a few rows

    Without `ORDER BY`, `LIMIT 10` may return *any* 10 rows. Sorting first makes the answer repeatable.
    """)
    return


@app.cell
def _(con, mo):
    q2_df = con.execute("""
        SELECT
            FlightDate,
            Reporting_Airline,
            Flight_Number_Reporting_Airline AS flight_num,
            Origin,
            Dest,
            DepDelay,
            ArrDelay,
            Distance
        FROM flight_delays
        ORDER BY FlightDate, Reporting_Airline, flight_num, Origin
        LIMIT 10
    """).df()
    mo.ui.table(q2_df, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 3 — Which airlines are in the data?

    `DISTINCT` keeps one row per different value.
    """)
    return


@app.cell
def _(con, mo):
    q3_df = con.execute("""
        SELECT DISTINCT Reporting_Airline
        FROM flight_delays
        ORDER BY Reporting_Airline
    """).df()
    mo.ui.table(q3_df, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 4 — Flights per quarter

    `GROUP BY` makes one group per quarter; `COUNT(*)` counts the rows in each group.
    """)
    return


@app.cell
def _(con, mo, ph):
    q4_df = con.execute("""
        SELECT
            Quarter,
            COUNT(*) AS flights
        FROM flight_delays
        GROUP BY Quarter
        ORDER BY Quarter
    """).df()
    mo.hstack(
        [
            mo.ui.table(q4_df, selection=None),
            ph.bar(q4_df, "Quarter", "flights", title="Flights per Quarter", ylabel="Flights"),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 5 — Flights per month

    The same pattern, one level finer. February is lowest; it also has the fewest days.
    """)
    return


@app.cell
def _(con, mo, ph):
    q5_df = con.execute("""
        SELECT
            Month,
            COUNT(*) AS flights
        FROM flight_delays
        GROUP BY Month
        ORDER BY Month
    """).df()
    mo.hstack(
        [
            mo.ui.table(q5_df, selection=None),
            ph.line(q5_df, "Month", "flights", title="Flights per Month",
                    xlabel="Month (1 = January)", ylabel="Flights"),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 6 — Flights per day of the week

    In this data `DayOfWeek` runs 1 = Monday … 7 = Sunday. Which day has the fewest flights?
    """)
    return


@app.cell
def _(con, mo, ph):
    q6_df = con.execute("""
        SELECT
            DayOfWeek,
            COUNT(*) AS flights
        FROM flight_delays
        GROUP BY DayOfWeek
        ORDER BY DayOfWeek
    """).df()
    mo.hstack(
        [
            mo.ui.table(q6_df, selection=None),
            ph.bar(q6_df, "DayOfWeek", "flights", title="Flights per Day of the Week",
                   xlabel="Day of week (1 = Monday … 7 = Sunday)", ylabel="Flights"),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 7 — The 10 busiest departure airports

    Group by the airport code **and** its city name: each code has exactly one city, so the groups don't change,
    and the city can be shown without an aggregate. Ties are broken by the airport code.
    """)
    return


@app.cell
def _(con, mo, ph):
    q7_df = con.execute("""
        SELECT
            Origin,
            OriginCityName,
            COUNT(*) AS departures
        FROM flight_delays
        GROUP BY Origin, OriginCityName
        ORDER BY departures DESC, Origin
        LIMIT 10
    """).df()
    mo.hstack(
        [
            mo.ui.table(q7_df, selection=None),
            ph.hbar(q7_df, "Origin", "departures", title="Top 10 Departure Airports",
                    xlabel="Departures", ylabel="Airport"),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 8 — Why were flights cancelled?

    `CancellationCode`: **A** = airline, **B** = weather, **C** = National Air System (air traffic control,
    heavy traffic), **D** = security. It is `NULL` for every flight that was *not* cancelled, so we filter first.
    """)
    return


@app.cell
def _(con, mo, ph):
    q8_df = con.execute("""
        SELECT
            CancellationCode,
            COUNT(*) AS cancelled_flights
        FROM flight_delays
        WHERE Cancelled = 1
        GROUP BY CancellationCode
        ORDER BY cancelled_flights DESC
    """).df()
    mo.hstack(
        [
            mo.ui.table(q8_df, selection=None),
            ph.bar(q8_df, "CancellationCode", "cancelled_flights",
                   title="Cancelled Flights by Reason", ylabel="Cancelled flights",
                   xlabel="A = airline · B = weather · C = air system · D = security"),
        ],
        widths=[1, 2],
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 9 — The 10 longest routes

    `DISTINCT` on (origin, destination, distance) gives one row per *combination*, not one per flight.
    Every route appears in both directions with the same distance, so we break ties by origin and destination.

    **Look closely:** EWR → OGG appears twice, at 4,904 and at 4,903 miles. `DISTINCT` compares every selected
    column, so one route with two reported distances becomes two rows.
    """)
    return


@app.cell
def _(con, mo):
    q9_df = con.execute("""
        SELECT DISTINCT
            Origin,
            OriginCityName,
            Dest,
            DestCityName,
            Distance
        FROM flight_delays
        ORDER BY Distance DESC, Origin, Dest
        LIMIT 10
    """).df()
    mo.ui.table(q9_df, selection=None)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Query 10 — Average arrival delay per airline

    **Data trap:** cancelled and diverted flights never arrived, so their `ArrDelay` is `NULL`. `AVG` skips
    `NULL`s anyway; the `WHERE` makes that choice visible. (One more flight, YX 5859 JFK → MVY on 2025-09-06,
    is neither cancelled nor diverted and still has no arrival time, so it is skipped too.)
    A negative average would mean "early on average".
    """)
    return


@app.cell
def _(con, mo, ph):
    q10_df = con.execute("""
        SELECT
            Reporting_Airline,
            COUNT(*)                AS completed_flights,
            ROUND(AVG(ArrDelay), 2) AS avg_arr_delay_min,
            ROUND(AVG(Distance), 1) AS avg_distance_mi
        FROM flight_delays
        WHERE Cancelled = 0 AND Diverted = 0
        GROUP BY Reporting_Airline
        ORDER BY avg_arr_delay_min DESC, Reporting_Airline
    """).df()
    mo.hstack(
        [
            mo.ui.table(q10_df, selection=None),
            ph.bar_vs_zero(q10_df, "Reporting_Airline", "avg_arr_delay_min",
                           title="Average Arrival Delay per Airline (minutes)",
                           xlabel="Airline", ylabel="Minutes (below 0 = early)"),
        ],
        widths=[1, 2],
    )
    return


if __name__ == "__main__":
    app.run()
