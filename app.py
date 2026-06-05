"""
PCP Production Planner — Horizon 1 Web App
-------------------------------------------
Run with:  python app.py
Then open  http://localhost:5000  in your browser.
"""

import io
import os
import threading
import time
import webbrowser

import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file

app = Flask(__name__)

INPUT_FILE = "PCP_Production_Planner.xlsx"
DAYS = 30
TARGET_COVER_DAYS = 3
MIN_RUN_HOURS = 0.5

# Cached CSVs from the last Generate Plan run (for the download buttons)
_last_plan_csv = None
_last_proj_csv = None


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def read_excel_data():
    """Read all sheets from the Excel workbook (file does not need to be closed)."""
    return pd.read_excel(INPUT_FILE, sheet_name=None, engine="openpyxl")


# ---------------------------------------------------------------------------
# Planning algorithm  —  identical logic to run_planner.py, file I/O removed
# ---------------------------------------------------------------------------

def run_planning(forecast, xl):
    """
    forecast : dict  {product_id: [float * 30]}
    xl       : dict of DataFrames from read_excel_data()
    Returns  : (plan_df, proj_df)
    """
    pm = xl["Product_Master"]
    mm = xl["Machine_Master"]
    op = xl["Opening_Stock"]

    prod = {}
    for _, row in pm.iterrows():
        prod[row["product_id"]] = {
            "presses": str(row["compatible_presses"]).split(";"),
            "uph": float(row["units_per_hour"]),
            "min_batch": float(row["min_batch"]),
            "co": float(row["changeover_min"]) / 60.0,
        }

    press_hours = {}
    for _, row in mm.iterrows():
        press_hours[row["press_id"]] = float(row["available_hours_per_day"])

    stock = {}
    for _, row in op.iterrows():
        stock[row["product_id"]] = float(row["opening_stock_units"])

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

    plan_df = pd.DataFrame(
        plan_rows,
        columns=["day", "press_id", "product_id", "run_hours", "units"],
    )
    proj_df = pd.DataFrame(
        projection,
        index=["Day_" + str(d) for d in range(1, DAYS + 1)],
    ).T
    proj_df.index.name = "product_id"

    return plan_df, proj_df


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    day_cols = ["Day_" + str(d) for d in range(1, DAYS + 1)]
    try:
        xl = read_excel_data()
        fc = xl["Forecast"]
        forecast_rows = []
        for _, row in fc.iterrows():
            r = {"product_id": str(row["product_id"])}
            for c in day_cols:
                r[c] = int(row[c]) if pd.notna(row[c]) else 0
            forecast_rows.append(r)
        return render_template(
            "index.html",
            forecast_rows=forecast_rows,
            day_cols=day_cols,
            error=None,
        )
    except Exception as exc:
        return render_template(
            "index.html",
            forecast_rows=[],
            day_cols=day_cols,
            error=str(exc),
        )


@app.route("/generate", methods=["POST"])
def generate():
    global _last_plan_csv, _last_proj_csv
    try:
        body = request.get_json(force=True)
        forecast_raw = body.get("forecast", [])
        if not forecast_raw:
            return jsonify({"ok": False, "error": "No forecast data received."})

        day_cols = ["Day_" + str(d) for d in range(1, DAYS + 1)]
        forecast = {
            row["product_id"]: [float(row.get(c) or 0) for c in day_cols]
            for row in forecast_raw
        }

        xl = read_excel_data()
        plan_df, proj_df = run_planning(forecast, xl)

        # Cache for download buttons
        buf = io.StringIO()
        plan_df.to_csv(buf, index=False)
        _last_plan_csv = buf.getvalue()

        buf = io.StringIO()
        proj_df.to_csv(buf)
        _last_proj_csv = buf.getvalue()

        stockouts = int((proj_df < 0).sum().sum())

        return jsonify({
            "ok": True,
            "plan": plan_df.to_dict(orient="records"),
            "projection": proj_df.reset_index().to_dict(orient="records"),
            "proj_cols": ["product_id"] + list(proj_df.columns),
            "plan_count": len(plan_df),
            "stockouts": stockouts,
        })
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)})


@app.route("/download/plan")
def download_plan():
    if _last_plan_csv is None:
        return "Generate a plan first.", 400
    return send_file(
        io.BytesIO(_last_plan_csv.encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="OUTPUT_plan.csv",
    )


@app.route("/download/projection")
def download_projection():
    if _last_proj_csv is None:
        return "Generate a plan first.", 400
    return send_file(
        io.BytesIO(_last_proj_csv.encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="OUTPUT_stock_projection.csv",
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _open_browser():
    time.sleep(1.2)
    webbrowser.open("http://localhost:5000")


if __name__ == "__main__":
    # Open browser once (skip in werkzeug reloader subprocess)
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        threading.Thread(target=_open_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, debug=True)
