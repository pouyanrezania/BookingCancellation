# Hotel Booking Cancellation Analysis

Could a hotel estimate cancellation risk using information from a booking? I compared logistic regression and a random forest on 26,565 later bookings. About 31.6% of them were canceled.

![Ranking cancellation risk](results.svg)

| Model | ROC-AUC | Average precision | Brier score |
|---|---:|---:|---:|
| Logistic regression | 0.6447 | 0.4066 | 0.2073 |
| Random forest | 0.6661 | 0.4254 | 0.2016 |

The forest ranked bookings a little better. Its probability estimates also had a lower average squared error (Brier score). I'd still check calibration by hotel and season before using those probabilities for staffing.

## Why I split by booking date

The file records arrival dates and lead times. I subtracted the lead time to estimate when each reservation was made.

- **Training.** I used 82,907 bookings made and resolved before January 2017. A December reservation canceled in February would have an unknown outcome at the cutoff, so I left it out of training.
- **Testing.** I scored bookings made from January 2017 onward. I used the final status date only to select training rows.
- **Inputs.** The [script](hotel_cancellation.py) uses hotel type, lead time, length of stay, adults and repeat guest status. I left out the final room assignment and booking changes, which may reflect later events.

The file contains final reservation records, so I can't verify that every field stayed unchanged after booking. The arrival-date cutoff also limits the lead times visible near the end.

## Run the comparison

~~~bash
python3 -m pip install -r requirements.txt
python3 hotel_cancellation.py
~~~

The script reads [Hotel Booking Demand via TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11) by Nuno Antonio, Ana de Almeida and Luis Nunes. To use a local copy, append the path to hotels.csv. [Saved scores](scores.csv)

[More projects by Pouyan Rezania](https://github.com/pouyanrezania)
