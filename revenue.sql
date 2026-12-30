-- One row per hotel, arrival month and year. Keep cancellations in the denominator.
SELECT hotel, year, month, COUNT(*) AS bookings, SUM(cancelled) AS cancelled,
       SUM(CASE WHEN cancelled = 0 THEN nights ELSE 0 END) AS stayed_nights,
       SUM(CASE WHEN cancelled = 0 THEN rate_cents * nights ELSE 0 END) AS value_cents
FROM bookings
WHERE year IN (2016, 2017) AND month BETWEEN 1 AND 8
  AND nights > 0 AND rate_cents >= 0 AND guests > 0
GROUP BY hotel, year, month
ORDER BY hotel, year, month
