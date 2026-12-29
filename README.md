# Flood risk report

A Python program that checks the weather for any city and estimates its flood risk as LOW, MODERATE or HIGH.

It uses live weather and the past seven days of rainfall from [Open-Meteo](https://open-meteo.com/). The result is a simple estimate, not an official flood warning.

## How it works

1. You enter a city name.
2. The program finds the city and downloads its current weather and past rainfall.
3. It works out the total, average, highest and lowest rainfall.
4. It adds up points using the rules below, then prints the risk and the reasons for it.

The code has three classes, each building on the one before: `Weather`, `RainfallAnalysis` and `FloodRisk`.

## How the score works

| Condition | Points |
| --- | --- |
| Raining 7.5 mm or more right now | 3 |
| Raining 2.5 mm or more right now | 1 |
| Seven-day average of 30 mm or more | 3 |
| Seven-day average of 15 mm or more | 1 |
| Last 3 days all had 30 mm or more | 3 |
| Last 2 days both had 30 mm or more | 2 |
| Wind of 40 km/h or more | 1 |

Only the higher rule counts in each pair. A total of 6 or more is HIGH, 3 to 5 is MODERATE, and anything less is LOW.

## How to run it

You need Python 3 and an internet connection. There is nothing else to install.

```
python flood_risk.py Bengaluru
```

## Sample result

From a run for Bengaluru on 11 December 2026:

```
===== FLOOD RISK ASSESSMENT =====
Risk category: LOW RISK
  - No major risk factors found.
(Simple estimate only - NOT an official flood warning.)
```

## Known limits

- The saved file, `weather_records.txt`, stores the variable names instead of the weather values. This still needs fixing.
- The limits for rain and wind are the same for every city.
- It does not look at river levels, drainage or the rain forecast.
- If two places share a name, it uses the first match.
