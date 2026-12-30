# Hotel Revenue and Cancellation Dashboard

**[Interview walkthrough + line-by-line explanation of the main Python script](INTERVIEW_CODE_WALKTHROUGH.md)** · **[Supporting Python and SQL code explained](ADDITIONAL_CODE_WALKTHROUGH.md)**

Why did room value rise when more guests canceled? I compared January through August in 2016 and 2017 at two hotels. Estimated room value rose 23.2%, even as the cancellation rate went from 34.9% to 38.8%.

[How I would explain this in an interview](#my-walkthrough)

[Download my interactive dashboard](https://raw.githubusercontent.com/pouyanrezania/BookingCancellation/main/index.html) · [Monthly results](monthly.csv) · [SQL](revenue.sql) · [Python](revenue.py)

Save index.html and open it in a browser to switch between hotels. It works offline.

![The dashboard compares monthly room values and separates rate changes from nights stayed.](preview.png)

## What I would check first

The city hotel accounted for about 64% of the increase and had the higher cancellation rate. I'd start there and check which booking channels had the most late cancellations. I would need resale and refund data before estimating any loss.

## How I separated rate and volume

1. I used the same eight arrival months in each year because the data ends in August 2017. I kept 77,005 bookings with guests, positive nights and a nonnegative rate. I kept cancellations when counting bookings.
2. For completed stays I multiplied the average daily rate by the nights booked. I grouped the whole stay under its arrival month. This estimates room value and does not measure cash collected.
3. I priced the 7,301 additional nights at the 2016 average rate. That accounted for 732,099 of the increase. Applying the rate difference to 2017 nights explained the remaining 1,115,595, about 60%. A change in room mix can also move the average rate.
4. My script checks each monthly group and compares the total with a separate sum from the raw rows. The dashboard checks the two effects against the total change every time I switch hotels.

Download [hotels.csv](https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv) and run `python3 revenue.py hotels.csv` to rebuild the dashboard and CSV. This part uses only Python's standard library.

## Hotel Booking Cancellation Analysis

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

## My walkthrough

**What got me interested?** I saw cancellations going up, but estimated room value was going up too. I wanted to explain how both could happen.

I started with the dates. The file ends in August, so I compared January through August in both years. I used [SQL](revenue.sql) to count all eligible reservations for the cancellation rate. For room value I only counted stays that went ahead. Otherwise I would have included nights nobody used.

**How did I check the result?** I rebuilt the total from the individual bookings in [Python](revenue.py). Then I asked what the extra 7,301 nights would have been worth at the old average rate. That explained about 40% of the increase. The remaining 60% came from the change in average rate. A different mix of rooms could explain some of that change.

The dashboard lets me repeat the comparison for each hotel. I'd look into the city hotel first because it contributed most of the growth and had more cancellations as a share of bookings. I also tested a cancellation model separately, using only outcomes resolved before training ended. To estimate actual lost revenue, I'd still need refunds and information about which rooms were resold.

## What I would tell a hotel manager

The 23.2% increase is estimated room value, not collected revenue. More completed nights and a higher average daily rate both contributed, even while cancellations increased. I would focus first on the city hotel, but I would not put a dollar figure on cancellation losses without refunds, resale and actual payment records. The dashboard helps narrow down where to investigate; it does not establish why guests canceled.

## How I would describe this project in an interview

I began with a business question that looked contradictory: how could room value rise while more bookings were canceled? I compared matching months across two years, calculated cancellation rates from eligible bookings, and estimated room value only for completed stays. I then separated the change into additional nights and changes in average rate, checking the totals against the source rows. I also ran a separate cancellation-risk experiment. The most important part was keeping estimated room value distinct from cash revenue.
