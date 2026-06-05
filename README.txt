PCP PRODUCTION PLANNER — CURRENT WORKING COPY
=============================================

This folder contains the production planner our planning team uses today.

FILES
-----
PCP_Production_Planner.xlsx   The planner. All inputs live here, across sheets:
                              Instructions, Forecast, Product_Master,
                              Machine_Master, Opening_Stock.
run_planner.py                The script that reads the workbook and produces
                              the plan + the 30-day stock projection.

HOW WE RUN IT TODAY
-------------------
1. Open the workbook; update the Forecast / Opening_Stock / master sheets.
2. SAVE and fully CLOSE the workbook (the script cannot read it while it is open).
3. In a terminal in this folder, run:   python run_planner.py
   (requires Python 3 with pandas and openpyxl installed)
4. The script writes two files:
       OUTPUT_plan.csv              what to run, on which press, for how long
       OUTPUT_stock_projection.csv  projected closing stock per product, Day_1..Day_30
5. Open those CSVs to read the result. Changed something? Go back to step 1.

That is the entire loop today. There is no interface — you edit a spreadsheet,
close it, run a script from a terminal, and open CSV files to see what happened.
