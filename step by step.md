# Hotel Revenue and Cancellation Dashboard

## How I would explain it in an interview

**What got me interested?** I saw cancellations going up, but estimated room value was going up too. I wanted to explain how both could happen.

I started with the dates. The file ends in August, so I compared January through August in both years. I used [SQL](revenue.sql) to count all eligible reservations for the cancellation rate. For room value I only counted stays that went ahead. Otherwise I would have included nights nobody used.

**How did I check the result?** I rebuilt the total from the individual bookings in [Python](revenue.py). Then I asked what the extra 7,301 nights would have been worth at the old average rate. That explained about 40% of the increase. The remaining 60% came from the change in average rate. A different mix of rooms could explain some of that change.

The dashboard lets me repeat the comparison for each hotel. I'd look into the city hotel first because it contributed most of the growth and had more cancellations as a share of bookings. I also tested a cancellation model separately, using only outcomes resolved before training ended. To estimate actual lost revenue, I'd still need refunds and information about which rooms were resold.

## A closer look at the code

- `booked = arrival - pd.to_timedelta`: Subtracting lead time estimates when the reservation was made. The cutoff must apply to booking time, not arrival time.
- `train = (booked < cutoff) & (closed < cutoff)`: A booking belongs in training only if it was booked and its cancellation outcome was known before 2017.
- `test = booked >= cutoff`: Later bookings form the test population, rather than a random sample mixed with earlier bookings.
- `StandardScaler()`: The scaler is inside the logistic pipeline, so it learns its parameters from the training rows during fit.
- `brier_score_loss`: Brier score checks probability error, which matters if cancellation scores inform staffing.

[Full line-by-line reference for the earlier version](https://github.com/pouyanrezania/BookingCancellation/blob/ee4d36358c1a8d76cb376db27f3190274d343768/step%20by%20step.md) · [Back to the project](README.md)
