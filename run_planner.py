"""
PCP Production Planner
----------------------
Reads PCP_Production_Planner.xlsx and writes the production plan and the
30-day stock projection to CSV files in the same folder.

USAGE:
    1. Make sure PCP_Production_Planner.xlsx is saved AND CLOSED.
    2. Run:  python run_planner.py
    3. Open OUTPUT_plan.csv and OUTPUT_stock_projection.csv to see the result.
"""

import pandas as pd

INPUT_FILE = "PCP_Production_Planner.xlsx"
DAYS = 30
TARGET_COVER_DAYS = 3      # try to keep this many days of stock ahead
MIN_RUN_HOURS = 0.5

print("Reading " + INPUT_FILE + " ...")
xl = pd.read_excel(INPUT_FILE, sheet_name=None)

fc = xl["Forecast"]
pm = xl["Product_Master"]
mm = xl["Machine_Master"]
op = xl["Opening_Stock"]

day_cols = ["Day_" + str(d) for d in range(1, DAYS + 1)]

forecast = {}
for _, row in fc.iterrows():
    forecast[row["product_id"]] = [row[c] for c in day_cols]

prod = {}
for _, row in pm.iterrows():
    prod[row["product_id"]] = {
        "presses": str(row["compatible_presses"]).split(";"),
        "uph": row["units_per_hour"],
        "min_batch": row["min_batch"],
        "co": row["changeover_min"] / 60.0,
    }

press_hours = {}
for _, row in mm.iterrows():
    press_hours[row["press_id"]] = row["available_hours_per_day"]

stock = {}
for _, row in op.iterrows():
    stock[row["product_id"]] = row["opening_stock_units"]

avg_demand = {p: sum(forecast[p]) / DAYS for p in forecast}

plan_rows = []
projection = {p: [] for p in forecast}

for d in range(DAYS):
    day = d + 1
    for press in press_hours:
        hours_left = press_hours[press]
        current = None
        made = set()
        while hours_left > MIN_RUN_HOURS:
            best = None
            best_cover = 999
            for p in forecast:
                if press not in prod[p]["presses"]:
                    continue
                if p in made:
                    continue
                cover = stock[p] / avg_demand[p] if avg_demand[p] else 999
                if cover < TARGET_COVER_DAYS and cover < best_cover:
                    best_cover = cover
                    best = p
            if best is None:
                break
            co = prod[best]["co"] if best != current else 0.0
            if hours_left - co <= MIN_RUN_HOURS:
                break
            run_hours = hours_left - co
            need_units = TARGET_COVER_DAYS * avg_demand[best] - stock[best]
            mb = prod[best]["min_batch"]
            need_units = max(mb, round(need_units / mb) * mb)
            cap_units = run_hours * prod[best]["uph"]
            units = min(need_units, cap_units)
            actual_hours = units / prod[best]["uph"] + co
            plan_rows.append([day, press, best, round(actual_hours, 2), int(units)])
            stock[best] += units
            hours_left -= actual_hours
            current = best
            made.add(best)

    for p in forecast:
        stock[p] -= forecast[p][d]
        projection[p].append(int(stock[p]))

plan_df = pd.DataFrame(plan_rows, columns=["day", "press_id", "product_id", "run_hours", "units"])
plan_df.to_csv("OUTPUT_plan.csv", index=False)

proj_df = pd.DataFrame(projection, index=["Day_" + str(d) for d in range(1, DAYS + 1)]).T
proj_df.index.name = "product_id"
proj_df.to_csv("OUTPUT_stock_projection.csv")

stockouts = (proj_df < 0).sum().sum()
print("Done. Wrote OUTPUT_plan.csv (" + str(len(plan_df)) + " runs) and OUTPUT_stock_projection.csv")
print("Negative-stock cells in projection: " + str(int(stockouts)))
