"""Build the comparison and an offline dashboard with Python's standard library."""

import calendar
import csv
import json
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path

root = Path(__file__).resolve().parent


def rows(file):
    # A row is a reservation, even if it was canceled.
    for r in csv.DictReader(file):
        nights = int(r["stays_in_weekend_nights"]) + int(r["stays_in_week_nights"])
        guests = sum(
            float(r[key]) for key in ["adults", "children", "babies"] if r[key] != "NA"
        )
        month = list(calendar.month_name).index(r["arrival_date_month"])
        cents = round(Decimal(r["adr"]) * 100)
        yield (
            r["hotel"],
            int(r["arrival_date_year"]),
            month,
            int(r["is_canceled"]),
            nights,
            cents,
            guests,
        )


def build(path):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE bookings(hotel, year, month, cancelled, nights, rate_cents, guests)"
    )
    with open(path, encoding="utf-8-sig") as file:
        db.executemany("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)", rows(file))
    assert db.execute("SELECT count(*) FROM bookings").fetchone()[0] == 119390
    data = [dict(r) for r in db.execute((root / "revenue.sql").read_text())]
    assert len(data) == 32
    for row in data:
        assert 0 <= row["cancelled"] <= row["bookings"] and row["stayed_nights"] > 0
    # Check the monthly totals against the original bookings.
    total = db.execute("""SELECT sum(nights*rate_cents) FROM bookings
        WHERE year IN (2016,2017) AND month<=8 AND nights>0 AND guests>0
        AND rate_cents>=0 AND cancelled=0""").fetchone()[0]
    assert total == sum(r["value_cents"] for r in data)
    with (root / "monthly.csv").open("w", newline="") as file:
        out = csv.DictWriter(file, data[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(data)
    page = (root / "template.html").read_text()
    (root / "index.html").write_text(
        page.replace("DATA_ROWS", json.dumps(data).replace("<", r"\u003c"))
    )
    for year in [2016, 2017]:
        a = [r for r in data if r["year"] == year]
        print(
            year,
            [
                sum(r[k] for r in a)
                for k in ["bookings", "cancelled", "stayed_nights", "value_cents"]
            ],
        )


if __name__ == "__main__":
    build(sys.argv[1])
