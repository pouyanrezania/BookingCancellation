# Interview walkthrough and line-by-line code guide

This guide explains the **current code in [hotel_cancellation.py](hotel_cancellation.py)**. It is written in first person so I can practice explaining my decisions in a job interview. The code comments and line references describe the repository version reviewed for this guide; they are not a claim that every experiment was done in this exact order.

## How I would explain the project in an interview

**Question: What problem were you trying to solve?**

I estimated booking dates from arrival dates and lead time, kept only labels known before 2017 for training, then compared logistic regression with a random forest on later bookings.

**Question: What was the most important design decision?**

A cancellation prediction is only useful if the outcome was already known when training. I also compared ranking and calibration, not just accuracy.

**Question: How did you work through it, step by step?**

1. I identified the business question and checked which dataset fields could answer it.
2. I read and prepared the records, paying attention to missing values, dates, joins and possible leakage.
3. I created features or SQL summaries using the code linked below.
4. I chose a simple comparison or baseline before interpreting the more complex method.
5. I evaluated results with the metric that matches the business question.
6. I checked limitations and saved results so another person could review them.

**Question: What would you improve next?**

I would test the approach on newer and more varied data, add checks for unusual inputs, and compare the practical cost of mistakes before recommending operational use.

## Code walkthrough: `hotel_cancellation.py`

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
| 10 | `from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss` | Imports average_precision_score, roc_auc_score, brier_score_loss from sklearn.metrics so this script can use those functions or models. |
| 11 | ` ` | Blank line separating logical steps for readability. |
| 12 | `source = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"` | Assigns the expression "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv" to source; this prepares a value used by the next analysis step. |
| 13 | `data = pd.read_csv(sys.argv[1] if len(sys.argv) &gt; 1 else source)` | Reads the specified CSV into data for analysis. |
| 14 | `arrival = pd.to_datetime(` | Assigns the expression pd.to_datetime( to arrival; this prepares a value used by the next analysis step. |
| 15 | `    data.arrival_date_year.astype(str)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 16 | `    + " "` | This line contributes + " " to the surrounding operation; I would explain it together with the preceding and following lines. |
| 17 | `    + data.arrival_date_month` | This line contributes + data.arrival_date_month to the surrounding operation; I would explain it together with the preceding and following lines. |
| 18 | `    + " "` | This line contributes + " " to the surrounding operation; I would explain it together with the preceding and following lines. |
| 19 | `    + data.arrival_date_day_of_month.astype(str),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 20 | `    format="%Y %B %d",` | Assigns the expression "%Y %B %d", to format; this prepares a value used by the next analysis step. |
| 21 | `)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 22 | `# Back up from arrival to estimate the booking day.` | Documents the reason for the next operation:  |
| 23 | `booked = arrival - pd.to_timedelta(data.lead_time, unit="D")` | Assigns the expression arrival - pd.to_timedelta(data.lead_time, unit="D") to booked; this prepares a value used by the next analysis step. |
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
| 42 | `    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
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
| 57 | `            brier_score_loss(y[test], probability),` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 58 | `        ]` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 59 | `    )` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 60 | `result = pd.DataFrame(rows, columns=["model", "roc_auc", "average_precision", "brier"])` | Creates a structured pandas table called result to organize features or results. |
| 61 | `print(train.sum(), test.sum(), y[test].mean())` | Prints a check or result so I can inspect what the run produced. |
| 62 | `print(result.round(4).to_string(index=False))` | Prints a check or result so I can inspect what the run produced. |
| 63 | `result.to_csv(Path(__file__).with_name("scores.csv"), index=False, float_format="%.5f")` | Exports the result results to CSV so they can be reviewed independently of the code. |
| 64 | ` ` | Blank line separating logical steps for readability. |

## Files to open during an interview

- [Main script](hotel_cancellation.py) — point to the exact operation while explaining it.
- [README](README.md) — discuss the measured outcomes and limitations.

**Important:** This guide documents the current main Python script. Other scripts, SQL, notebooks and dashboards in this repository may have additional implementation details; they are not covered line by line here.
