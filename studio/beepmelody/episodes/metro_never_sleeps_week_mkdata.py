"""metro-never-sleeps (decision 1c = 'semaine'): one average week of NYC subway entries, hour by hour (168 values).
Source: MTA Subway Hourly Ridership: Beginning 2025 (data.ny.gov 5wq4-mkjj), Q1 2026, summed over all stations
(metro_never_sleeps_nyc_daily_hourly_q1_2026.json). Average per weekday x hour.
Excluded days: holidays (Jan 1-2, Jan 19, Feb 16), NYC public-school recess Feb 17-20, snowstorm days
(Jan 25-26, Feb 22-23), DST change Mar 8 (23-hour day).
Writes metro_never_sleeps_week.csv (day,hour,entries,n_days,source)."""
import json, csv, os, datetime as dt, collections
HERE = os.path.dirname(os.path.abspath(__file__))
EXCL = {"2026-01-01", "2026-01-02", "2026-01-19", "2026-02-16", "2026-02-17", "2026-02-18", "2026-02-19",
        "2026-02-20", "2026-01-25", "2026-01-26", "2026-02-22", "2026-02-23", "2026-03-08"}
SRC = ("MTA Subway Hourly Ridership: Beginning 2025 (data.ny.gov 5wq4-mkjj), subway entries summed by hour, "
       "mean per weekday Q1 2026 (excl. holidays Jan 1-2, Jan 19, Feb 16; school recess Feb 17-20; storm days "
       "Jan 25-26, Feb 22-23; DST day Mar 8); day totals cross-checked vs MTA Daily Ridership (data.ny.gov sayj-mze2)")
rows = json.load(open(os.path.join(HERE, "metro_never_sleeps_nyc_daily_hourly_q1_2026.json")))
acc = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    d = r["d"][:10]
    if d in EXCL: continue
    wd = dt.date.fromisoformat(d).weekday()
    acc[wd][int(r["h"])].append(float(r["r"]))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
with open(os.path.join(HERE, "metro_never_sleeps_week.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["day", "hour", "entries", "n_days", "source"])
    for wd in range(7):
        for h in range(24):
            v = acc[wd][h]
            w.writerow([DAYS[wd], h, round(sum(v) / len(v)), len(v), SRC])
print("ok")
