# PCP Production Planner — How to Use It

This is the new browser-based production planner. Once it is set up, you
use it entirely in your web browser — no spreadsheet juggling, no terminal
commands, no saving and closing files.

---

## One-Time Setup

Do this once. You will not need to repeat it.

### Step 1 — Check that Python is installed

1. Press the **Windows key**, type `cmd`, and press **Enter**. A black window opens.
2. Type `python --version` and press **Enter**.
3. If you see something like `Python 3.11.0` you are ready. Go to **Step 2**.
4. If you see an error, go to **[python.org/downloads](https://www.python.org/downloads/)**,
   download the latest version, and run the installer.
   **Important:** during installation, tick the box that says **"Add Python to PATH"**
   before clicking Install.

### Step 2 — Install the required packages

1. Open the folder that contains `app.py` (this folder).
2. Click in the address bar at the top of the File Explorer window,
   type `cmd`, and press **Enter**. A black window opens, already in the right folder.
3. Type the following and press **Enter**:

   ```
   pip install -r requirements.txt
   ```

4. Wait for it to finish — you will see a line that says "Successfully installed".
   This takes about a minute the first time.

That is all the setup you ever need to do.

---

## Daily Use

### Starting the planner

Double-click **`start.bat`** in this folder.

- A black window will appear — **leave it open**. It is running the planner in the background.
- Your browser will open automatically and show the planner.

> **Browser did not open?** Open your browser and go to: `http://localhost:5000`

---

### Using the planner

**Step 1 — Edit the forecast**

The table on the page shows each product across 30 days. Click on any number and
type a new value. Use **Tab** to move to the next cell, or just click wherever you want.

*Tip: you do not need to edit every cell. Only change the numbers that are wrong.*

**Step 2 — Click "Generate Plan"**

Click the blue **Generate Plan** button at the top-right of the forecast table.
The planner runs and results appear below within a few seconds.

**Step 3 — Read the results**

Two tables appear below the forecast:

- **Production Plan** — every scheduled run: which day, which press, which product,
  how long to run it, and how many units to make.
- **30-Day Stock Projection** — the expected closing stock for each product on each day.
  Numbers shown in **red** mean the stock would go negative (a stockout). If you see
  red cells, try adjusting the forecast or flag it to your team.

A green banner at the top of the results means no stockouts.
A yellow banner means there are stockouts — the number is shown there.

**Step 4 — Download (optional)**

Click **"↓ Download CSV"** next to either table to save it as a spreadsheet file
you can share with others.

**To try a different forecast:** just change the numbers and click **Generate Plan** again.
Everything is instant — no file management required.

**To go back to the original Excel numbers:** click **"↺ Reset to Excel Values"**
at the top of the forecast table. This reloads the page and fills in whatever is
currently saved in `PCP_Production_Planner.xlsx`.

---

### Stopping the planner

Close the black window (or click inside it and press **Ctrl + C**).
You can safely close your browser tab at any time.

---

## Frequently Asked Questions

**Can I keep Excel open while using the planner?**
Yes. You no longer need to close the Excel file. The planner reads it directly.

**Do my edits in the browser get saved to Excel?**
No. Edits in the browser are only used for that run. If you want them saved,
update the Excel file manually and then click "Reset to Excel Values".

**Can I change the product master, machine master, or opening stock?**
Yes — edit those sheets in Excel as usual. Every time you click "Generate Plan",
the app re-reads those sheets from the Excel file automatically.

**Something went wrong / I see an error message**
- Check that `PCP_Production_Planner.xlsx` is in the same folder as `app.py`.
- Make sure the black window is still open (if it closed, double-click `start.bat` again).
- If the problem continues, contact your IT support team.

---

## File Reference

| File | What it is |
|------|-----------|
| `app.py` | The planner application — do not delete |
| `start.bat` | Double-click this to start the planner |
| `PCP_Production_Planner.xlsx` | The input data file — edit master data here |
| `requirements.txt` | Package list (used only during setup) |
| `run_planner.py` | The original script — kept for reference, not needed for daily use |
