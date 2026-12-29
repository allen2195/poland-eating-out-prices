"""Poland eating out vs grocery prices, Eurostat HICP, 2020 to 2025.

Question: since 2020, which rose faster in Poland, food bought to cook
at home or catering services such as restaurants and cafes? How does
that compare with the EU27?

Source: Eurostat dataset prc_hicp_midx, unit I15 (index, 2015 = 100),
COICOP CP011 (food) and CP111 (catering services), monthly, Poland
and EU27_2020, January 2020 to December 2025. Fetched from the
Eurostat dissemination API. The series checked on 29 December 2026
ends in December 2025.

Limit: HICP tracks consumer prices, not volumes, margins or delivery
fees. Catering services cover restaurants, cafes and canteens, so this
is a menu price signal, not a food delivery price index.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).parent

LABELS = {"CP011": "Food (groceries)", "CP111": "Catering services"}
GEOS = {"PL": "Poland", "EU27_2020": "EU27"}


def fetch():
    params = [
        ("format", "JSON"), ("lang", "EN"), ("unit", "I15"),
        ("geo", "PL"), ("geo", "EU27_2020"),
        ("coicop", "CP011"), ("coicop", "CP111"),
        ("sinceTimePeriod", "2020-01"), ("untilTimePeriod", "2025-12"),
    ]
    url = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/"
           "data/prc_hicp_midx?" + urllib.parse.urlencode(params))
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)


def decode(data):
    """Decode a JSON-stat response into a list of row dicts."""
    dims = list(data["dimension"].keys())
    cats = []
    for dim in dims:
        index = data["dimension"][dim]["category"]["index"]
        cats.append(sorted(index, key=lambda code: index[code]))
    rows = []
    for position, value in data["value"].items():
        position = int(position)
        coords = []
        for size in reversed(data["size"]):
            coords.append(position % size)
            position //= size
        coords = list(reversed(coords))
        row = {dims[i]: cats[i][coords[i]] for i in range(len(dims))}
        row["index_2015_100"] = value
        rows.append(row)
    return rows


data = fetch()
rows = decode(data)
rows.sort(key=lambda r: (r["geo"], r["coicop"], r["time"]))

# Rebase every series to January 2020 = 100 so growth is comparable.
base_value = {(r["geo"], r["coicop"]): r["index_2015_100"]
              for r in rows if r["time"] == "2020-01"}
for r in rows:
    r["rebased_jan2020_100"] = round(
        100 * r["index_2015_100"] / base_value[(r["geo"], r["coicop"])], 2)

with open(BASE / "data/eurostat_hicp_food_catering.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["geo", "country", "coicop", "category", "month",
                     "index_2015_100", "rebased_jan2020_100"])
    for r in rows:
        writer.writerow([r["geo"], GEOS[r["geo"]], r["coicop"],
                         LABELS[r["coicop"]], r["time"],
                         r["index_2015_100"], r["rebased_jan2020_100"]])


def series(geo, coicop):
    return {r["time"]: r["index_2015_100"] for r in rows
            if r["geo"] == geo and r["coicop"] == coicop}


def change_pct(s, start, end):
    return round(100 * (s[end] / s[start] - 1), 1)


def yoy(s, month):
    year, mon = month.split("-")
    return round(100 * (s[month] / s[f"{int(year) - 1}-{mon}"] - 1), 1)


summary = {
    "source": "Eurostat prc_hicp_midx, I15, CP011 food, CP111 catering",
    "eurostat_updated": data.get("updated"),
    "months": "2020-01 to 2025-12",
    "cumulative_change_jan2020_to_dec2025_pct": {},
    "dec2025_yoy_pct": {},
    "peak_yoy": {},
}
for geo in GEOS:
    for coicop in LABELS:
        s = series(geo, coicop)
        key = f"{GEOS[geo]} {LABELS[coicop]}"
        summary["cumulative_change_jan2020_to_dec2025_pct"][key] = \
            change_pct(s, "2020-01", "2025-12")
        summary["dec2025_yoy_pct"][key] = yoy(s, "2025-12")
        rates = {m: yoy(s, m) for m in sorted(s) if m >= "2021-01"}
        peak_month = max(rates, key=rates.get)
        summary["peak_yoy"][key] = {"month": peak_month,
                                    "pct": rates[peak_month],
                                    "lowest_yoy_pct": min(rates.values())}

pl_food = series("PL", "CP011")
pl_catering = series("PL", "CP111")
summary["poland_catering_relative_to_food_change_pct"] = round(100 * (
    (pl_catering["2025-12"] / pl_catering["2020-01"]) /
    (pl_food["2025-12"] / pl_food["2020-01"]) - 1), 1)
summary["poland_months_catering_yoy_above_food_yoy"] = sum(
    1 for m in sorted(pl_food)
    if m >= "2021-01" and yoy(pl_catering, m) > yoy(pl_food, m))
summary["months_with_yoy"] = 60

(BASE / "data/summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))

# Chart: rebased price paths, Poland solid, EU27 dashed.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import date

def points(geo, coicop):
    s = series(geo, coicop)
    months = sorted(s)
    x = [date(int(m[:4]), int(m[5:]), 1) for m in months]
    y = [100 * s[m] / s["2020-01"] for m in months]
    return x, y

fig, ax = plt.subplots(figsize=(10, 6))
styles = [
    ("PL", "CP111", "#1e3a8a", "-", "Poland, catering services"),
    ("PL", "CP011", "#dc2626", "-", "Poland, food (groceries)"),
    ("EU27_2020", "CP111", "#93c5fd", "--", "EU27, catering services"),
    ("EU27_2020", "CP011", "#fca5a5", "--", "EU27, food (groceries)"),
]
for geo, coicop, color, linestyle, label in styles:
    x, y = points(geo, coicop)
    ax.plot(x, y, color=color, linestyle=linestyle, linewidth=2.2,
            label=label)
    ax.annotate(f"{y[-1]:.0f}", (x[-1], y[-1]), textcoords="offset points",
                xytext=(6, 0), va="center", fontsize=10, color=color,
                weight="bold")
ax.set_ylabel("Price index, January 2020 = 100")
ax.set_title("Eating out in Poland rose 71% since 2020.\n"
             "Groceries rose 47%, and the EU went the other way",
             fontsize=13, weight="bold")
ax.set_xlim(date(2020, 1, 1), date(2026, 4, 1))
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)
fig.tight_layout()
fig.savefig(BASE / "charts/poland_eating_out_vs_groceries.png", dpi=200)
