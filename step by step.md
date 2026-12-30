# Step by Step

This guide follows the actual project workflow and source code. Each numbered row points to the corresponding source line; multi-line expressions should be read as a unit.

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

The table follows the source file in order and keeps the original line numbers. Empty lines and closing punctuation are omitted; read multiline expressions together.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Compare cancellation risk scores across booking dates."""` | States the purpose of this script or function for readers of the source. |
| 3 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 4 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 5 | `import pandas as pd` | Makes pandas as pd available from the installed Python package for the operations in this script. |
| 6 | `from sklearn.linear_model import LogisticRegression` | Makes LogisticRegression available from sklearn.linear_model for the operations in this script. |
| 7 | `from sklearn.ensemble import RandomForestClassifier` | Tests nonlinear interactions as an alternative to the scaled logistic baseline. |
| 8 | `from sklearn.preprocessing import StandardScaler` | Makes StandardScaler available from sklearn.preprocessing for the operations in this script. |
| 9 | `from sklearn.pipeline import make_pipeline` | Makes make_pipeline available from sklearn.pipeline for the operations in this script. |
| 10 | `from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss` | Evaluates how well scores rank canceled bookings above noncanceled bookings. |
| 12 | `source = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"` | Sets the original TidyTuesday hotel-bookings CSV as the default input; a local file path can override it. |
| 13 | `data = pd.read_csv(sys.argv[1] if len(sys.argv) &gt; 1 else source)` | Reads the selected CSV columns into a pandas table, keeping source loading separate from transformations. |
| 14 | `arrival = pd.to_datetime(` | Parses dates into a consistent datetime type for cutoff and grouping calculations. |
| 15 | `    data.arrival_date_year.astype(str)` | Converts the data type so the next calculation uses the intended numeric or text representation. |
| 16 | `    + " "` | Adds a space between the year and month when constructing an arrival date string. |
| 17 | `    + data.arrival_date_month` | Appends the month name to the arrival-date string. |
| 18 | `    + " "` | Adds another space before the day number so pandas can parse the full date. |
| 19 | `    + data.arrival_date_day_of_month.astype(str),` | Converts the data type so the next calculation uses the intended numeric or text representation. |
| 20 | `    format="%Y %B %d",` | Stores "%Y %B %d", in format; this value is used by the following analysis step. |
| 22 | `# Back up from arrival to estimate the booking day.` | Back up from arrival to estimate the booking day. This documents the choice immediately below. |
| 23 | `booked = arrival - pd.to_timedelta(data.lead_time, unit="D")` | Lead time links the arrival date back to an estimated reservation date, which determines the chronological split. |
| 24 | `closed = pd.to_datetime(data.reservation_status_date)` | Uses the date the booking outcome became known; this is essential to prevent using labels unavailable at training time. |
| 25 | `cutoff = pd.Timestamp("2017-01-01")` | Stores pd.Timestamp("2017-01-01") in cutoff; this value is used by the following analysis step. |
| 26 | `# Use only outcomes already known when the test period begins.` | Use only outcomes already known when the test period begins. This documents the choice immediately below. |
| 27 | `train = (booked &lt; cutoff) & (closed &lt; cutoff)` | Stores (booked < cutoff) & (closed < cutoff) in train; this value is used by the following analysis step. |
| 28 | `test = booked &gt;= cutoff` | Stores booked >= cutoff in test; this value is used by the following analysis step. |
| 29 | `assert not (train & test).any()` | Fails early if not (train & test).any() is false, preventing an unexpected input from silently reaching the report. |
| 30 | `x = data[` | Stores data[ in x; this value is used by the following analysis step. |
| 31 | `    [` | Begins the list of model input fields; cancellation status is intentionally excluded. |
| 32 | `        "lead_time",` | Lead time links the arrival date back to an estimated reservation date, which determines the chronological split. |
| 33 | `        "stays_in_weekend_nights",` | Specifies "stays_in_weekend_nights" as an input field, configuration value, or output label for the surrounding statement. |
| 34 | `        "stays_in_week_nights",` | Specifies "stays_in_week_nights" as an input field, configuration value, or output label for the surrounding statement. |
| 35 | `        "adults",` | Specifies "adults" as an input field, configuration value, or output label for the surrounding statement. |
| 36 | `        "is_repeated_guest",` | Specifies "is_repeated_guest" as an input field, configuration value, or output label for the surrounding statement. |
| 38 | `].copy()` | Copies the filtered rows to avoid modifying a view of the original table. |
| 39 | `x["city_hotel"] = data.hotel.eq("City Hotel").astype(int)` | Converts the data type so the next calculation uses the intended numeric or text representation. |
| 40 | `y = data.is_canceled` | This is the observed cancellation label, not a feature to pass into the model. |
| 41 | `models = {` | Stores { in models; this value is used by the following analysis step. |
| 42 | `    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),` | Specifies "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)) as an input field, configuration value, or output label for the surrounding statement. |
| 43 | `    "forest": RandomForestClassifier(` | Tests nonlinear interactions as an alternative to the scaled logistic baseline. |
| 44 | `        n_estimators=80, min_samples_leaf=40, random_state=42` | Stores 80, min_samples_leaf=40, random_state=42 in n_estimators; this value is used by the following analysis step. |
| 47 | `rows = []` | Stores [] in rows; this value is used by the following analysis step. |
| 48 | `for name, model in models.items():` | Repeats the following operation for each name, model taken from models.items(). |
| 49 | `    model.fit(x[train], y[train])` | Fits the model using the explicitly supplied training features and targets. |
| 50 | `    # Save the chance of cancellation for each test booking.` | Save the chance of cancellation for each test booking. This documents the choice immediately below. |
| 51 | `    probability = model.predict_proba(x[test])[:, 1]` | Computes positive-class scores for ranking and probability evaluation. |
| 52 | `    rows.append(` | Adds the computed record to the results being assembled. |
| 53 | `        [` | Begins the list of fields or arguments for this operation. |
| 54 | `            name,` | Uses name, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 55 | `            roc_auc_score(y[test], probability),` | Evaluates how well scores rank canceled bookings above noncanceled bookings. |
| 56 | `            average_precision_score(y[test], probability),` | Evaluates the precision-recall ranking, useful when the positive class is less frequent. |
| 57 | `            brier_score_loss(y[test], probability),` | Measures squared error in cancellation probabilities rather than only ranking quality. |
| 60 | `result = pd.DataFrame(rows, columns=["model", "roc_auc", "average_precision", "brier"])` | Constructs a table of intermediate features or reported results. |
| 61 | `print(train.sum(), test.sum(), y[test].mean())` | Totals the specified observations after the current filter or grouping. |
| 62 | `print(result.round(4).to_string(index=False))` | Rounds the stated measure at this step; the precision should match the reporting unit. |
| 63 | `result.to_csv(Path(__file__).with_name("scores.csv"), index=False, float_format="%.5f")` | Exports the resulting table as CSV so the calculation can be checked independently. |


## Supporting Python and SQL files

## [revenue.py](revenue.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Build the comparison and an offline dashboard with Python's standard library."""` | States the purpose of this script or function for readers of the source. |
| 3 | `import calendar` | Makes calendar available from the installed Python package for the operations in this script. |
| 4 | `import csv` | Makes csv available from the installed Python package for the operations in this script. |
| 5 | `import json` | Makes json available from the installed Python package for the operations in this script. |
| 6 | `import sqlite3` | Makes sqlite3 available from the installed Python package for the operations in this script. |
| 7 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 8 | `from decimal import Decimal` | Makes Decimal available from decimal for the operations in this script. |
| 9 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 11 | `root = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in root; this value is used by the following analysis step. |
| 14 | `def rows(file):` | Defines rows as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 15 | `    # A row is a reservation, even if it was canceled.` | A row is a reservation, even if it was canceled. This documents the choice immediately below. |
| 16 | `    for r in csv.DictReader(file):` | Adds a space between the year and month when constructing an arrival date string. |
| 17 | `        nights = int(r["stays_in_weekend_nights"]) + int(r["stays_in_week_nights"])` | Appends the month name to the arrival-date string. |
| 18 | `        guests = sum(` | Adds another space before the day number so pandas can parse the full date. |
| 19 | `            float(r[key]) for key in ["adults", "children", "babies"] if r[key] != "NA"` | Uses float(r[key]) for key in ["adults", "children", "babies"] if r[key] != "NA" as part of the surrounding calculation; the adjacent lines complete this statement. |
| 21 | `        month = list(calendar.month_name).index(r["arrival_date_month"])` | Stores list(calendar.month_name).index(r["arrival_date_month"]) in month; this value is used by the following analysis step. |
| 22 | `        cents = round(Decimal(r["adr"]) * 100)` | Rounds the stated measure at this step; the precision should match the reporting unit. |
| 23 | `        yield (` | Uses yield ( as part of the surrounding calculation; the adjacent lines complete this statement. |
| 24 | `            r["hotel"],` | Uses r["hotel"], as part of the surrounding calculation; the adjacent lines complete this statement. |
| 25 | `            int(r["arrival_date_year"]),` | Uses int(r["arrival_date_year"]), as part of the surrounding calculation; the adjacent lines complete this statement. |
| 26 | `            month,` | Uses month, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 27 | `            int(r["is_canceled"]),` | This is the observed cancellation label, not a feature to pass into the model. |
| 28 | `            nights,` | Uses nights, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 29 | `            cents,` | Uses cents, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 30 | `            guests,` | Uses guests, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 34 | `def build(path):` | Defines build as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 35 | `    db = sqlite3.connect(":memory:")` | Stores sqlite3.connect(":memory:") in db; this value is used by the following analysis step. |
| 36 | `    db.row_factory = sqlite3.Row` | Uses db.row_factory = sqlite3.Row as part of the surrounding calculation; the adjacent lines complete this statement. |
| 37 | `    db.execute(` | Runs the SQL statement against the database at this point in the pipeline. |
| 38 | `        "CREATE TABLE bookings(hotel, year, month, cancelled, nights, rate_cents, guests)"` | Specifies "CREATE TABLE bookings(hotel, year, month, cancelled, nights, rate_cents, guests)" as an input field, configuration value, or output label for the surrounding statement. |
| 40 | `    with open(path, encoding="utf-8-sig") as file:` | Uses a context manager for open(path, encoding="utf-8-sig") as file so the file or database resource is released after this block. |
| 41 | `        db.executemany("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)", rows(file))` | Uses db.executemany("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)", rows(file)) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 42 | `    assert db.execute("SELECT count(*) FROM bookings").fetchone()[0] == 119390` | Fails early if db.execute("SELECT count(*) FROM bookings").fetchone()[0] == 119390 is false, preventing an unexpected input from silently reaching the report. |
| 43 | `    data = [dict(r) for r in db.execute((root / "revenue.sql").read_text())]` | Runs the SQL statement against the database at this point in the pipeline. |
| 44 | `    assert len(data) == 32` | Fails early if len(data) == 32 is false, preventing an unexpected input from silently reaching the report. |
| 45 | `    for row in data:` | Repeats the following operation for each row taken from data. |
| 46 | `        assert 0 &lt;= row["cancelled"] &lt;= row["bookings"] and row["stayed_nights"] &gt; 0` | Fails early if 0 <= row["cancelled"] <= row["bookings"] and row["stayed_nights"] > 0 is false, preventing an unexpected input from silently reaching the report. |
| 47 | `    # Check the monthly totals against the original bookings.` | Check the monthly totals against the original bookings. This documents the choice immediately below. |
| 48 | `    total = db.execute("""SELECT sum(nights*rate_cents) FROM bookings` | Runs the SQL statement against the database at this point in the pipeline. |
| 49 | `        WHERE year IN (2016,2017) AND month&lt;=8 AND nights&gt;0 AND guests&gt;0` | Applies the condition year IN (2016,2017) AND month<=8 AND nights>0 AND guests>0 to filter or validate the result. |
| 50 | `        AND rate_cents&gt;=0 AND cancelled=0""").fetchone()[0]` | Applies the condition rate_cents>=0 AND cancelled=0""").fetchone()[0] to filter or validate the result. |
| 51 | `    assert total == sum(r["value_cents"] for r in data)` | Fails early if total == sum(r["value_cents"] for r in data) is false, preventing an unexpected input from silently reaching the report. |
| 52 | `    with (root / "monthly.csv").open("w", newline="") as file:` | Uses a context manager for (root / "monthly.csv").open("w", newline="") as file so the file or database resource is released after this block. |
| 53 | `        out = csv.DictWriter(file, data[0].keys(), lineterminator="\n")` | Stores csv.DictWriter(file, data[0].keys(), lineterminator="\n") in out; this value is used by the following analysis step. |
| 54 | `        out.writeheader()` | Uses out.writeheader() as part of the surrounding calculation; the adjacent lines complete this statement. |
| 55 | `        out.writerows(data)` | Writes the calculated result to a reproducible output file. |
| 56 | `    page = (root / "template.html").read_text()` | Stores (root / "template.html").read_text() in page; this value is used by the following analysis step. |
| 57 | `    (root / "index.html").write_text(` | Writes the calculated result to a reproducible output file. |
| 58 | `        page.replace("DATA_ROWS", json.dumps(data).replace("&lt;", r"\u003c"))` | Replaces the named output placeholder with calculated values before saving the report. |
| 60 | `    for year in [2016, 2017]:` | Repeats the following operation for each year taken from [2016, 2017]. |
| 61 | `        a = [r for r in data if r["year"] == year]` | Stores [r for r in data if r["year"] == year] in a; this value is used by the following analysis step. |
| 62 | `        print(` | Prints the calculated result so the exported output can be checked. |
| 63 | `            year,` | Uses year, as part of the surrounding calculation; the adjacent lines complete this statement. |
| 64 | `            [` | Begins the list of fields or arguments for this operation. |
| 65 | `                sum(r[k] for r in a)` | Uses sum(r[k] for r in a) as part of the surrounding calculation; the adjacent lines complete this statement. |
| 66 | `                for k in ["bookings", "cancelled", "stayed_nights", "value_cents"]` | Iterates over the listed cases so each uses the same calculation and reporting structure. |
| 71 | `if __name__ == "__main__":` | Runs the following block only when __name__ == "__main__" is true. |
| 72 | `    build(sys.argv[1])` | Uses build(sys.argv[1]) as part of the surrounding calculation; the adjacent lines complete this statement. |

## [revenue.sql](revenue.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- One row per hotel, arrival month and year. Keep cancellations in the denominator.` | One row per hotel, arrival month and year. Keep cancellations in the denominator. This comment states the rule for the following query. |
| 2 | `SELECT hotel, year, month, COUNT(*) AS bookings, SUM(cancelled) AS cancelled,` | Counts canceled reservations within each hotel-month group. |
| 3 | `       SUM(CASE WHEN cancelled = 0 THEN nights ELSE 0 END) AS stayed_nights,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 4 | `       SUM(CASE WHEN cancelled = 0 THEN rate_cents * nights ELSE 0 END) AS value_cents` | Estimates the booked room value of completed stays; this is not necessarily cash received. |
| 5 | `FROM bookings` | Identifies the source relation for the selected fields. |
| 6 | `WHERE year IN (2016, 2017) AND month BETWEEN 1 AND 8` | Restricts the eligible records according to the stated business and date rules. |
| 7 | `  AND nights &gt; 0 AND rate_cents &gt;= 0 AND guests &gt; 0` | Adds another eligibility condition to the preceding WHERE or JOIN clause. |
| 8 | `GROUP BY hotel, year, month` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 9 | `ORDER BY hotel, year, month` | Makes output ordering deterministic or sets the ranking priority. |



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
