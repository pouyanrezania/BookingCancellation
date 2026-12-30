# Additional code walkthroughs — Python and SQL

These notes follow the **current source files**. I use them to practice explaining what I wrote, why a step matters, and what could go wrong. Each table follows physical source lines, including comments and multiline statements. Lines that continue a statement should be read together.

## Interview explanation

**How did I build the analysis?** I started with the source tables and their keys, prepared the fields needed for the question, checked totals or dates, compared the results with a baseline where relevant, and exported the outputs for review.

**Why did I use both Python and SQL?** Python helps me load files, check inputs, automate the process and evaluate models. SQL makes joins, aggregations, ranking and reconciliation easier to audit.

**How do I know the numbers are trustworthy?** I check row counts, missing data, time cutoffs, grouping levels, and source-to-report totals. I also describe what the available data cannot prove.

## [revenue.py](revenue.py)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Build the comparison and an offline dashboard with Python's standard library."""` | Documents the script or function's purpose. |
| 2 | ` ` | Spacing separates the next logical step. |
| 3 | `import calendar` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 4 | `import csv` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 5 | `import json` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 6 | `import sqlite3` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 7 | `import sys` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 8 | `from decimal import Decimal` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 9 | `from pathlib import Path` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 10 | ` ` | Spacing separates the next logical step. |
| 11 | `root = Path(__file__).resolve().parent` | Stores an intermediate value or configuration that the following code uses. |
| 12 | ` ` | Spacing separates the next logical step. |
| 13 | ` ` | Spacing separates the next logical step. |
| 14 | `def rows(file):` | Defines a reusable function to keep this part of the analysis separate. |
| 15 | `    # A row is a reservation, even if it was canceled.` | Explains the reason for the next data-processing step. |
| 16 | `    for r in csv.DictReader(file):` | Repeats the same operation for each table, record, model, or reporting group. |
| 17 | `        nights = int(r["stays_in_weekend_nights"]) + int(r["stays_in_week_nights"])` | Stores an intermediate value or configuration that the following code uses. |
| 18 | `        guests = sum(` | Stores an intermediate value or configuration that the following code uses. |
| 19 | `            float(r[key]) for key in ["adults", "children", "babies"] if r[key] != "NA"` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 20 | `        )` | Closes the list, function call, or mapping begun on earlier lines. |
| 21 | `        month = list(calendar.month_name).index(r["arrival_date_month"])` | Stores an intermediate value or configuration that the following code uses. |
| 22 | `        cents = round(Decimal(r["adr"]) * 100)` | Controls numerical precision, which is important for financial amounts. |
| 23 | `        yield (` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 24 | `            r["hotel"],` | Adds an argument or field to the multiline expression immediately above. |
| 25 | `            int(r["arrival_date_year"]),` | Adds an argument or field to the multiline expression immediately above. |
| 26 | `            month,` | Adds an argument or field to the multiline expression immediately above. |
| 27 | `            int(r["is_canceled"]),` | Adds an argument or field to the multiline expression immediately above. |
| 28 | `            nights,` | Adds an argument or field to the multiline expression immediately above. |
| 29 | `            cents,` | Adds an argument or field to the multiline expression immediately above. |
| 30 | `            guests,` | Adds an argument or field to the multiline expression immediately above. |
| 31 | `        )` | Closes the list, function call, or mapping begun on earlier lines. |
| 32 | ` ` | Spacing separates the next logical step. |
| 33 | ` ` | Spacing separates the next logical step. |
| 34 | `def build(path):` | Defines a reusable function to keep this part of the analysis separate. |
| 35 | `    db = sqlite3.connect(":memory:")` | Stores an intermediate value or configuration that the following code uses. |
| 36 | `    db.row_factory = sqlite3.Row` | Stores an intermediate value or configuration that the following code uses. |
| 37 | `    db.execute(` | Runs the SQL operation or data-quality check against the database. |
| 38 | `        "CREATE TABLE bookings(hotel, year, month, cancelled, nights, rate_cents, guests)"` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 39 | `    )` | Closes the list, function call, or mapping begun on earlier lines. |
| 40 | `    with open(path, encoding="utf-8-sig") as file:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 41 | `        db.executemany("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)", rows(file))` | Loads records into a database for SQL aggregation and reconciliation. |
| 42 | `    assert db.execute("SELECT count(*) FROM bookings").fetchone()[0] == 119390` | Checks an expected property and stops if the data or result is inconsistent. |
| 43 | `    data = [dict(r) for r in db.execute((root / "revenue.sql").read_text())]` | Runs the SQL operation or data-quality check against the database. |
| 44 | `    assert len(data) == 32` | Checks an expected property and stops if the data or result is inconsistent. |
| 45 | `    for row in data:` | Repeats the same operation for each table, record, model, or reporting group. |
| 46 | `        assert 0 &lt;= row["cancelled"] &lt;= row["bookings"] and row["stayed_nights"] &gt; 0` | Checks an expected property and stops if the data or result is inconsistent. |
| 47 | `    # Check the monthly totals against the original bookings.` | Explains the reason for the next data-processing step. |
| 48 | `    total = db.execute("""SELECT sum(nights*rate_cents) FROM bookings` | Runs the SQL operation or data-quality check against the database. |
| 49 | `        WHERE year IN (2016,2017) AND month&lt;=8 AND nights&gt;0 AND guests&gt;0` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 50 | `        AND rate_cents&gt;=0 AND cancelled=0""").fetchone()[0]` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 51 | `    assert total == sum(r["value_cents"] for r in data)` | Checks an expected property and stops if the data or result is inconsistent. |
| 52 | `    with (root / "monthly.csv").open("w", newline="") as file:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 53 | `        out = csv.DictWriter(file, data[0].keys(), lineterminator="\n")` | Stores an intermediate value or configuration that the following code uses. |
| 54 | `        out.writeheader()` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 55 | `        out.writerows(data)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 56 | `    page = (root / "template.html").read_text()` | Stores an intermediate value or configuration that the following code uses. |
| 57 | `    (root / "index.html").write_text(` | Saves results so someone can inspect the output without rerunning every step. |
| 58 | `        page.replace("DATA_ROWS", json.dumps(data).replace("&lt;", r"\u003c"))` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 59 | `    )` | Closes the list, function call, or mapping begun on earlier lines. |
| 60 | `    for year in [2016, 2017]:` | Repeats the same operation for each table, record, model, or reporting group. |
| 61 | `        a = [r for r in data if r["year"] == year]` | Stores an intermediate value or configuration that the following code uses. |
| 62 | `        print(` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 63 | `            year,` | Adds an argument or field to the multiline expression immediately above. |
| 64 | `            [` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 65 | `                sum(r[k] for r in a)` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 66 | `                for k in ["bookings", "cancelled", "stayed_nights", "value_cents"]` | Repeats the same operation for each table, record, model, or reporting group. |
| 67 | `            ],` | Closes the list, function call, or mapping begun on earlier lines. |
| 68 | `        )` | Closes the list, function call, or mapping begun on earlier lines. |
| 69 | ` ` | Spacing separates the next logical step. |
| 70 | ` ` | Spacing separates the next logical step. |
| 71 | `if __name__ == "__main__":` | Checks a condition before choosing which code path to run. |
| 72 | `    build(sys.argv[1])` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 73 | ` ` | Spacing separates the next logical step. |

## [revenue.sql](revenue.sql)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- One row per hotel, arrival month and year. Keep cancellations in the denominator.` | This SQL comment explains the purpose of the next query section. |
| 2 | `SELECT hotel, year, month, COUNT(*) AS bookings, SUM(cancelled) AS cancelled,` | Selects the fields and calculated measures required by the report. |
| 3 | `       SUM(CASE WHEN cancelled = 0 THEN nights ELSE 0 END) AS stayed_nights,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 4 | `       SUM(CASE WHEN cancelled = 0 THEN rate_cents * nights ELSE 0 END) AS value_cents` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 5 | `FROM bookings` | Sets the source table for this query step. |
| 6 | `WHERE year IN (2016, 2017) AND month BETWEEN 1 AND 8` | Applies a business rule or date filter to limit which records count. |
| 7 | `  AND nights &gt; 0 AND rate_cents &gt;= 0 AND guests &gt; 0` | Applies a business rule or date filter to limit which records count. |
| 8 | `GROUP BY hotel, year, month` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 9 | `ORDER BY hotel, year, month` | Sorts the output to make the results easier to inspect or rank. |
| 10 | ` ` | Spacing separates the next logical step. |

## Questions I should be ready to answer

**Why not trust a successful run by itself?** Because a script can run without errors and still join records incorrectly, use a future date, or calculate a misleading denominator.

**What would you do with a new dataset?** I would inspect its schema and row counts, verify the keys and date definitions, rerun the checks, and compare outputs before interpreting any result.

**What is the main limitation?** The dataset and the chosen aggregation or training window determine which conclusions are supported. A dashboard is a summary, not independent proof of causation.
