# Project and Code Explain Step by Step

This document describes the project workflow and explains the code in the repository. Line numbers refer to the linked source files. For multiline statements, the explanation should be read together with the surrounding lines.

## Project overview

I estimated booking dates from arrival dates and lead time, kept only labels known before 2017 for training, then compared logistic regression with a random forest on later bookings.

## Main technical decision

A cancellation prediction is only useful if the outcome was already known when training. I also compared ranking and calibration, not just accuracy.

## Project workflow

1. Read the hotel booking records and reconstruct approximate booking dates by subtracting `lead_time` from arrival dates.
2. Use `reservation_status_date` to require that training outcomes were known before the 2017 cutoff.
3. Keep later bookings for testing and select lead time, stay length, party size, repeat status and hotel type as predictors.
4. Fit a scaled logistic regression and a random forest, then compare ROC-AUC, average precision and Brier score.
5. Separately calculate booked nights and estimated room value in `revenue.py` and `revenue.sql`; avoid calling that estimate collected revenue.
6. Export `scores.csv`, monthly summaries and the offline dashboard, keeping predictive and descriptive results separate.

## Key code decisions

- `booked = arrival - pd.to_timedelta`: Subtracting lead time estimates when the reservation was made. The cutoff must apply to booking time, not arrival time.
- `train = (booked < cutoff) & (closed < cutoff)`: A booking belongs in training only if it was booked and its cancellation outcome was known before 2017.
- `test = booked >= cutoff`: Later bookings form the test population, rather than a random sample mixed with earlier bookings.
- `StandardScaler()`: The scaler is inside the logistic pipeline, so it learns its parameters from the training rows during fit.
- `brier_score_loss`: Brier score checks probability error, which matters if cancellation scores inform staffing.

## Main source file: `hotel_cancellation.py`

The table follows the actual file **line by line**, including imports, comments and lines that continue a longer expression. For multiline Python statements, read adjacent rows together. Explanations describe what the code does and why that operation belongs in the analysis.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Compare cancellation risk scores across booking dates."""` | Module or function description, included to explain the purpose of this code. |
| 2 | ` ` | Blank line separating logical steps for readability. |
| 3 | `from pathlib import Path` | Imports Path from pathlib so this script can use those functions or models. |
| 4 | `import sys` | Imports sys for the data-processing or program operations used below. |
| 5 | `import pandas as pd` | Imports pandas as pd for the data-processing or program operations used below. |
| 6 | `from sklearn.linear_model import LogisticRegression` | Imports LogisticRegression from sklearn.linear_model so this script can use those functions or models. |
| 7 | `from sklearn.ensemble import RandomForestClassifier` | Imports RandomForestClassifier from sklearn.ensemble so this script can use those functions or models. |
| 8 | `from sklearn.preprocessing import StandardScaler` | Imports StandardScaler from sklearn.preprocessing so this script can use those functions or models. |
| 9 | `from sklearn.pipeline import make_pipeline` | Imports make_pipeline from sklearn.pipeline so this script can use those functions or models. |
| 10 | `from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss` | Brier score checks probability error, which matters if cancellation scores inform staffing. |
| 11 | ` ` | Blank line separating logical steps for readability. |
| 12 | `source = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"` | Assigns the expression "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv" to source; this prepares a value used by the next analysis step. |
| 13 | `data = pd.read_csv(sys.argv[1] if len(sys.argv) &gt; 1 else source)` | Reads the specified CSV into data for analysis. |
| 14 | `arrival = pd.to_datetime(` | Assigns the expression pd.to_datetime( to arrival; this prepares a value used by the next analysis step. |
| 15 | `    data.arrival_date_year.astype(str)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 16 | `    + " "` | This line contributes + " " to the surrounding operation; The code shows it together with the preceding and following lines. |
| 17 | `    + data.arrival_date_month` | This line contributes + data.arrival_date_month to the surrounding operation; The code shows it together with the preceding and following lines. |
| 18 | `    + " "` | This line contributes + " " to the surrounding operation; The code shows it together with the preceding and following lines. |
| 19 | `    + data.arrival_date_day_of_month.astype(str),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 20 | `    format="%Y %B %d",` | Assigns the expression "%Y %B %d", to format; this prepares a value used by the next analysis step. |
| 21 | `)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 22 | `# Back up from arrival to estimate the booking day.` | Documents the reason for the next operation:  |
| 23 | `booked = arrival - pd.to_timedelta(data.lead_time, unit="D")` | Subtracting lead time estimates when the reservation was made. The cutoff must apply to booking time, not arrival time. |
| 24 | `closed = pd.to_datetime(data.reservation_status_date)` | Assigns the expression pd.to_datetime(data.reservation_status_date) to closed; this prepares a value used by the next analysis step. |
| 25 | `cutoff = pd.Timestamp("2017-01-01")` | Assigns the expression pd.Timestamp("2017-01-01") to cutoff; this prepares a value used by the next analysis step. |
| 26 | `# Use only outcomes already known when the test period begins.` | Documents the reason for the next operation:  |
| 27 | `train = (booked &lt; cutoff) & (closed &lt; cutoff)` | Assigns the expression (booked < cutoff) & (closed < cutoff) to train; this prepares a value used by the next analysis step. |
| 28 | `test = booked &gt;= cutoff` | Assigns the expression booked >= cutoff to test; this prepares a value used by the next analysis step. |
| 29 | `assert not (train & test).any()` | Checks not (train & test).any() to catch an unexpected data or pipeline condition early. |
| 30 | `x = data[` | Assigns the expression data[ to x; this prepares a value used by the next analysis step. |
| 31 | `    [` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 32 | `        "lead_time",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 33 | `        "stays_in_weekend_nights",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 34 | `        "stays_in_week_nights",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 35 | `        "adults",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 36 | `        "is_repeated_guest",` | Specifies a named input field, output column, option, or text value used by the surrounding statement. |
| 37 | `    ]` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 38 | `].copy()` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 39 | `x["city_hotel"] = data.hotel.eq("City Hotel").astype(int)` | Creates or updates column "city_hotel" in x using data.hotel.eq("City Hotel").astype(int). |
| 40 | `y = data.is_canceled` | Assigns the expression data.is_canceled to y; this prepares a value used by the next analysis step. |
| 41 | `models = {` | Assigns the expression { to models; this prepares a value used by the next analysis step. |
| 42 | `    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),` | The scaler is inside the logistic pipeline, so it learns its parameters from the training rows during fit. |
| 43 | `    "forest": RandomForestClassifier(` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 44 | `        n_estimators=80, min_samples_leaf=40, random_state=42` | Assigns the expression 80, min_samples_leaf=40, random_state=42 to n_estimators; this prepares a value used by the next analysis step. |
| 45 | `    ),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 46 | `}` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 47 | `rows = []` | Assigns the expression [] to rows; this prepares a value used by the next analysis step. |
| 48 | `for name, model in models.items():` | Loops over models.items(), assigning each item to name, model so the same operation runs for every item. |
| 49 | `    model.fit(x[train], y[train])` | Fits model on the specified training inputs and labels; this is the learning step. |
| 50 | `    # Save the chance of cancellation for each test booking.` | Documents the reason for the next operation:  |
| 51 | `    probability = model.predict_proba(x[test])[:, 1]` | Computes predicted class probabilities and stores them in probability for ranking or evaluation. |
| 52 | `    rows.append(` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 53 | `        [` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 54 | `            name,` | Adds an argument or element to the multiline operation being built here. |
| 55 | `            roc_auc_score(y[test], probability),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 56 | `            average_precision_score(y[test], probability),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 57 | `            brier_score_loss(y[test], probability),` | Brier score checks probability error, which matters if cancellation scores inform staffing. |
| 58 | `        ]` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 59 | `    )` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 60 | `result = pd.DataFrame(rows, columns=["model", "roc_auc", "average_precision", "brier"])` | Creates a structured pandas table called result to organize features or results. |
| 61 | `print(train.sum(), test.sum(), y[test].mean())` | Prints a check or result so I can inspect what the run produced. |
| 62 | `print(result.round(4).to_string(index=False))` | Prints a check or result so I can inspect what the run produced. |
| 63 | `result.to_csv(Path(__file__).with_name("scores.csv"), index=False, float_format="%.5f")` | Exports the result results to CSV so they can be reviewed independently of the code. |
| 64 | ` ` | Blank line separating logical steps for readability. |


## Supporting Python and SQL files

## [revenue.py](revenue.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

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

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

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



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
