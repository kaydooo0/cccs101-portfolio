# **DEVLOG NI KAYDO**

---

## Part 1: Planning and Setup

**Goal:** Build a simple, beginner-friendly app that can add, show, search, update, delete, and summarize lost and found items, and keep the data saved between runs.

**Data design:** Each item is a dictionary stored in a list. Items are saved in two CSV files, one per report type, so the file an item sits in matches its type.

| Column | Type | Example |
|---|---|---|
| `item_id` | int | `1` |
| `item_name` | text | `Blue Umbrella` |
| `report_type` | `Lost` or `Found` | `Lost` |
| `location` | text | `Library` |
| `date_reported` | text (YYYY-MM-DD) | `2026-12-01` |
| `status` | `Open`, `Claimed`, `Returned` | `Open` |
| `estimated_value` | float (PHP) | `250.0` |

**Setup decisions:**
- Constants at the top (`DATA_FOLDER`, `CSV_FILES`, `FIELDS`, `REPORT_TYPES`, `STATUSES`) so file names and choices are defined in one place.
- `CSV_FILES` is a dictionary that maps `"Lost"` to `lost.csv` and `"Found"` to `found.csv`. (instead of `records.csv` i split them into 2 which is the lost/found.csv so if the lost items were found, they automatically transfer to found csv)
- `load_items()` reads both files into one list, converts `item_id` to an int and `estimated_value` to a float, and sorts by ID. Damaged rows are skipped instead of crashing the program.
- `save_items()` splits the list by `report_type` and rewrites both files.
- Input helpers (`get_text`, `get_whole_number`, `get_value`, `get_date`, `choose_from_list`) keep asking until the answer is valid.

**Concepts practiced:** variables, constants, dictionaries, lists, functions, CSV reading and writing, `try/except`, `while` loops for validation.

---

## Part 2: Building the Core Features

The main menu runs inside a `while True` loop in `main()`. An `if/elif/else` chain sends the user's choice to the right function.

| # | Feature | Function | How it works |
|---|---|---|---|
| 1 | Add an item | `add_item()` | Asks for type, name, location, date, and value. New items start as `Open`. Uses `get_next_id()` to make the ID. |
| 2 | Show all items | `display_items()` | Prints a formatted table with `print_table()` and the total count. |
| 3 | Search by name | `search_items()` | Case-insensitive "contains" search that loops through the list and builds a `matches` list. |
| 4 | Update status | `update_status()` | Finds the item with `find_item()`, then lets the user pick a new status. |
| 5 | Delete an item | `delete_item()` | Finds the item, asks for `y/n` confirmation, then removes it and saves. |
| 6 | Show summary | `show_summary()` | Counts Lost and Found, counts by status (using `dict.get`), totals the value of Open items, and finds the busiest location. |

**Notes on how it works:**
- `find_item()` returns the actual dictionary from the list, so changing `item["status"]` updates the list directly.
- Every change calls `save_items()` right away, so closing the program never loses data.
- `print_table()` uses f-string formatting (`:<20`, `:>11.2f`) to line up the columns.

**Concepts practiced:** `if/elif/else`, `for` loops, f-strings, dictionary counting, searching a list, user confirmation.

---

## Part 3: Improvements, Limitations, and Next Steps

**Improvements added after the core features worked:**
- **3-digit IDs:** `format_id()` shows IDs as `001`, `002`, `003`. The CSV still stores plain numbers, and typing `1` or `001` both work.
- **Return to menu:** `choose_from_list(..., allow_return=True)` lets the user type `0` to cancel when adding an item or choosing a status.
- **Automatic transfer:** When a Lost item is marked `Claimed` or `Returned`, it becomes `Found` and moves from `lost.csv` to `found.csv`.
- **Activity log:** `log_activity()` writes a timestamped line to `activity_log.txt` for every action, including cancellations, failed lookups, and invalid menu choices. If logging fails, the program ignores it so it never crashes the app.
- **Cleaner screen:** `clear_screen()` clears the console after a menu choice and again after "Press Enter to return to the menu." It uses `cls` on Windows and `clear` on Mac/Linux.
- **ASCII banner:** A title banner is shown above the menu.

**Known limitations:**
- `get_next_id()` uses the highest ID plus 1, so if the newest item is deleted, its ID can be reused later.
- A damaged CSV row is skipped on load, so it disappears from the file on the next save. Keep a backup of the `data` folder.
- Long item names (over 19 characters) and locations (over 15) are cut off in the table, but the CSV keeps the full text.
- A Found item that is later claimed stays in `found.csv`, since only Lost items are moved.
- The search only looks at item names, not locations.

**Next steps (ideas):**
- Add search by location or by status.
- Add a "contact name" column.
- Sort the table by date.
- Give each item a permanent ID that is never reused.

**What I practiced overall:** breaking a program into small functions, validating input with loops and `try/except`, saving data with CSV files, and testing by running through each menu option, including bad input.