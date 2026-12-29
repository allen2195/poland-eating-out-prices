# Project 9: Eating out in Poland got 71% pricier. Groceries did not keep up

Question: since 2020, which rose faster in Poland, food bought to cook at home or catering services such as restaurants and cafes?

Limit first: these are consumer price indexes, not volumes, margins or delivery fees. Catering services cover restaurants, cafes and canteens, so this is a menu price signal, not a food delivery price index. The Eurostat series checked on 29 December 2026 ends in December 2025.

## Findings

- Poland, January 2020 to December 2025: catering services up 70.8%, food up 47.0%. Eating out became 16.2% more expensive relative to groceries.
- The EU27 went the other way: food up 36.4%, catering up 32.6%. Poland is not just a stronger version of the EU pattern, the order flipped.
- Grocery inflation spiked and cooled. Polish food inflation peaked at 25.1% year on year in March 2023 and was down to 2.1% by December 2025.
- Catering inflation never cooled the same way. It peaked lower, at 20.9% in December 2022, but its lowest year on year rate in 2021 to 2025 was still 5.2%, the December 2025 rate.
- In 48 of the 60 months from January 2021 to December 2025, catering inflation in Poland was above food inflation.

![Poland eating out vs groceries, 2020 to 2025](charts/poland_eating_out_vs_groceries.png)

## So what

For a restaurant, cafe or food delivery team in Poland, the pressure is not a one year shock that is now over. Menu prices were still rising 5.2% year on year in December 2025 while grocery prices rose 2.1%, so the home cooking alternative keeps getting relatively cheaper. That puts the work on value: bundle pricing, smaller entry items, loyalty offers and repeat customer economics, rather than waiting for price pressure to pass. It also means a demand forecast that uses one food inflation number for both groceries and eating out will miss the split.

## Data and method

Source: Eurostat dataset prc_hicp_midx, HICP monthly index (2015 = 100), COICOP CP011 Food and CP111 Catering services, Poland and EU27, January 2020 to December 2025, fetched from the Eurostat dissemination API on 29 December 2026.

- https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_midx

`analysis.py` fetches the data, rebases each series to January 2020 = 100, computes cumulative change, year on year rates and the relative price change, and writes `data/eurostat_hicp_food_catering.csv`, `data/summary.json` and the chart.

Tools: Python, matplotlib.
