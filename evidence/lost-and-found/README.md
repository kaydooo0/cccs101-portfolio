# Campus Lost and Found Manager

A command-line program that records lost and found items on campus, tracks whether each one has been claimed or returned, and summarizes the results.

## Problem and User

**Who it helps:** students who lose belongings, and the staff or student volunteers who receive found items and have to match them back to their owners.

**Why it matters:** without one shared record, lost items are forgotten in drawers or passed around by word of mouth, and owners never find out their things were turned in. A simple, searchable list makes it easier to reunite items with their owners, so fewer usable belongings are thrown away or replaced.

**SDG supported:** SDG 12 – Responsible Consumption and Production (reusing and returning items instead of letting them go to waste).

## Features

| # | Feature | What it does |
|---|---------|--------------|
| F1 | Add a lost or found item | Records the item name, where it was lost/found, the date, and an estimated value. New items start as `Open`. |
| F2 | Display all recorded items | Shows every item in one table, sorted by ID. |
| F3 | Search items by name | Case-insensitive search for part of an item's name. |
| F4 | Update an item's status | Changes an item to `Open`, `Claimed`, or `Returned`. A `Lost` item that becomes `Claimed` or `Returned` is moved from `lost.csv` to `found.csv`. |
| F5 | Delete an item | Removes an item after a `y/n` confirmation. |
| F6 | Display a summary | Shows total items, Lost vs. Found counts, a count per status, the total value of `Open` items, and the busiest location. |

Menu option 7 exits the program.

## How to Run

**Python version:** Python 3.7 or newer (developed and tested with Python 3.12).

1. Open a terminal in the project folder (the one that contains `main.py` and the `data` folder).

2. Create a virtual environment:

   ```
   python -m venv venv
   ```

3. Activate it:

   - Windows (PowerShell / Command Prompt): `venv\Scripts\activate`
   - macOS / Linux: `source venv/bin/activate`

4. Run the program:

   ```
   python main.py
   ```

This project uses only Python's standard library (`csv`, `os`, `datetime`), so there are no packages to install and no `requirements.txt` is needed.

> Run the program from the project folder. The `data` folder is located relative to where you start it.
> The banner is wide, so use a terminal window at least 120 characters wide.

## Data Files

All files are in the `data/` folder. The program creates the folder and the CSV files' headers automatically when it first saves.

### `lost.csv` and `found.csv`

Both files use the same columns:

| Column | Meaning |
|--------|---------|
| `item_id` | Unique whole number. The next new item gets the highest existing ID plus 1. |
| `item_name` | What the item is (e.g., `Blue Umbrella`). |
| `report_type` | `Lost` or `Found`. On loading, the program decides this by which file the row is in. |
| `location` | Free-text place where the item was lost or found. |
| `date_reported` | Date in `YYYY-MM-DD` format. Pressing Enter uses today's date. |
| `status` | `Open`, `Claimed`, or `Returned`. |
| `estimated_value` | Estimated value in Philippine pesos (PHP). Stored as `0.0` if skipped. |

### `activity_log.txt`

A plain-text log that grows every time the program runs. Each line is:

```
YYYY-MM-DD HH:MM:SS | ACTION | details
```

It records program start and exit, every add, display, search, status update, transfer between files, delete (including cancelled ones), summary view, invalid menu choices, and any load or save problems.

## Known Limitations

- **Damaged CSV rows are lost on the next save.** If a row can't be read (for example, a non-numeric `item_id` or value), the program warns you and skips it, but the next save rewrites the files without that row, so it is gone for good. Back up the CSV files before editing them by hand.
- **IDs can be reused.** A new ID is the highest current ID plus 1, so if you delete the item with the highest ID, the next new item takes that same number.
- **Moved items lose their "Lost" label.** When a lost item is marked `Claimed` or `Returned`, it moves to `found.csv` and its type becomes `Found`. Setting it back to `Open` later does not move it back.
- **Search only checks the item name.** You can't search by location, date, or status, and there is no automatic matching of lost reports to found reports.
- **Little input checking on some fields.** Dates in the future are accepted, the same item name can be entered twice, and a hand-edited `status` that isn't one of the three allowed values is not rejected on load.
- **No owner or finder contact details, and no login.** Anyone using the program can delete or change any item.
- **Single user, local files only.** Two people can't safely use the same files at once, and a save fails if a CSV is open in another program (the program shows an error).
- **Log errors are silent.** If the log file can't be written, the program carries on without telling you.
- **Display is limited.** The table cuts item names to 19 characters and locations to 15, and values are only in PHP.

## Sources and Acknowledgments

Youtube
Habicode
Claude 


## **YOUTUBE LINK OF MY VIDEO!!!!!**

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is

https://youtu.be/H4c9ruli8is 

https://youtu.be/H4c9ruli8is
