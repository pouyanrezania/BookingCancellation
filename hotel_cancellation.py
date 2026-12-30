"""Compare cancellation risk scores across booking dates."""

from pathlib import Path
import sys
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss

source = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"
data = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else source)
arrival = pd.to_datetime(
    data.arrival_date_year.astype(str)
    + " "
    + data.arrival_date_month
    + " "
    + data.arrival_date_day_of_month.astype(str),
    format="%Y %B %d",
)
# Back up from arrival to estimate the booking day.
booked = arrival - pd.to_timedelta(data.lead_time, unit="D")
closed = pd.to_datetime(data.reservation_status_date)
cutoff = pd.Timestamp("2017-01-01")
# Use only outcomes already known when the test period begins.
train = (booked < cutoff) & (closed < cutoff)
test = booked >= cutoff
assert not (train & test).any()
x = data[
    [
        "lead_time",
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "adults",
        "is_repeated_guest",
    ]
].copy()
x["city_hotel"] = data.hotel.eq("City Hotel").astype(int)
y = data.is_canceled
models = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": RandomForestClassifier(
        n_estimators=80, min_samples_leaf=40, random_state=42
    ),
}
rows = []
for name, model in models.items():
    model.fit(x[train], y[train])
    # Save the chance of cancellation for each test booking.
    probability = model.predict_proba(x[test])[:, 1]
    rows.append(
        [
            name,
            roc_auc_score(y[test], probability),
            average_precision_score(y[test], probability),
            brier_score_loss(y[test], probability),
        ]
    )
result = pd.DataFrame(rows, columns=["model", "roc_auc", "average_precision", "brier"])
print(train.sum(), test.sum(), y[test].mean())
print(result.round(4).to_string(index=False))
result.to_csv(Path(__file__).with_name("scores.csv"), index=False, float_format="%.5f")
