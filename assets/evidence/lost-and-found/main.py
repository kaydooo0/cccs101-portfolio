import csv
import os
from datetime import date, datetime



DATA_FOLDER = "data"
LOST_FILENAME = os.path.join(DATA_FOLDER, "lost.csv")
FOUND_FILENAME = os.path.join(DATA_FOLDER, "found.csv")


CSV_FILES = {
    "Lost": LOST_FILENAME,
    "Found": FOUND_FILENAME,
}
LOG_FILENAME = os.path.join(DATA_FOLDER, "activity_log.txt")

FIELDS = [
    "item_id",
    "item_name",
    "report_type",
    "location",
    "date_reported",
    "status",
    "estimated_value",
]

REPORT_TYPES = ["Lost", "Found"]
STATUSES = ["Open", "Claimed", "Returned"]



def log_activity(action, details=""):
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"{timestamp} | {action} | {details}\n"

    try:
        os.makedirs(DATA_FOLDER, exist_ok=True)
        
        with open(LOG_FILENAME, "a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError:
        
        pass


def load_items():    
    items = []
    skipped = 0

    for report_type, filename in CSV_FILES.items():
        try:
            with open(filename, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                       
                        row["item_id"] = int(row["item_id"])
                        row["estimated_value"] = float(row["estimated_value"])
                        
                        row["report_type"] = report_type
                        items.append(row)
                    except (ValueError, KeyError, TypeError):
                        skipped += 1
        except FileNotFoundError:
            pass  
    if skipped > 0:
        print(f"Note: {skipped} damaged row(s) in the CSV files were skipped.")
        log_activity("LOAD_WARNING", f"{skipped} damaged row(s) skipped")

    
    items.sort(key=lambda item: item["item_id"])
    return items


def save_items(items):
    try:
        os.makedirs(DATA_FOLDER, exist_ok=True)
    except OSError:
        print("Error: Could not create the data folder.")
        log_activity("SAVE_ERROR", f"Could not create folder {DATA_FOLDER}")
        return

    for report_type, filename in CSV_FILES.items():
        
        matching = []
        for item in items:
            if item["report_type"] == report_type:
                matching.append(item)

        try:
            
            with open(filename, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(matching)
        except OSError:
            print(f"Error: Could not save {filename}. Is it open in another program?")
            log_activity("SAVE_ERROR", f"Could not write to {filename}")



def get_text(prompt):
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("  Please type something (this cannot be empty).")


def get_whole_number(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("  Please enter a whole number, like 3.")


def get_value(prompt):
    while True:
        text = input(prompt).strip()
        if text == "":
            return 0.0
        try:
            value = float(text)
            if value < 0:
                print("  The value cannot be negative.")
            else:
                return value
        except ValueError:
            print("  Please enter a number, like 250 or 99.50.")


def get_date(prompt):
    while True:
        text = input(prompt).strip()
        if text == "":
            return date.today().isoformat()
        try:
            return date.fromisoformat(text).isoformat()
        except ValueError:
            print("  Use the format YYYY-MM-DD, like 2008-10-14.")


def choose_from_list(title, options, allow_return=False):

    print(title)
    for i in range(len(options)):
        print(f"  {i + 1}. {options[i]}")
    if allow_return:
        print("  0. Return to menu")

    while True:
        try:
            number = int(input("Choose a number: "))
            if allow_return and number == 0:
                return None
            if 1 <= number <= len(options):
                return options[number - 1]
            if allow_return:
                print(f"  Please choose between 0 and {len(options)}.")
            else:
                print(f"  Please choose between 1 and {len(options)}.")
        except ValueError:
            print("  Please enter a number.")






def get_next_id(items):
    highest = 0
    for item in items:
        if item["item_id"] > highest:
            highest = item["item_id"]
    return highest + 1


def find_item(items, item_id):
    for item in items:
        if item["item_id"] == item_id:
            return item
    return None


def format_id(item_id):
    return f"{item_id:03d}"


def print_table(items):
    header = (
        f"{'ID':<4} {'Item':<20} {'Type':<6} {'Location':<16} "
        f"{'Date':<10} {'Status':<9} {'Value (PHP)':>11}"
    )
    print(header)
    print("-" * len(header))

    for item in items:
        print(
            f"{format_id(item['item_id']):<4} "
            f"{item['item_name'][:19]:<20} "
            f"{item['report_type']:<6} "
            f"{item['location'][:15]:<16} "
            f"{item['date_reported']:<10} "
            f"{item['status']:<9} "
            f"{item['estimated_value']:>11.2f}"
        )


# FEATURES hah

#F1: Add a lost or found item.
def add_item(items):
    
    print("\n--- Add an Item ---")
    report_type = choose_from_list(
        "Was the item lost or found?", REPORT_TYPES, allow_return=True
    )
    if report_type is None:
        log_activity("ADD_ITEM", "Cancelled: user returned to menu")
        print("Cancelled. Nothing was added.")
        return

    name = get_text("Item name (e.g., Blue Umbrella): ")
    location = get_text("Where was it lost/found? ")
    date_reported = get_date("Date (YYYY-MM-DD, or press Enter for today): ")
    value = get_value("Estimated value in PHP (press Enter to skip): ")

    new_item = {
        "item_id": get_next_id(items),
        "item_name": name,
        "report_type": report_type,
        "location": location,
        "date_reported": date_reported,
        "status": "Open",  # every new item starts as Open
        "estimated_value": value,
    }

    items.append(new_item)
    save_items(items)
    log_activity(
        "ADD_ITEM",
        f"Added '{name}' (ID {format_id(new_item['item_id'])}, {report_type}, {location})",
    )
    print(f"\nSaved! '{name}' was added with ID {format_id(new_item['item_id'])}.")

  #F2: Display all recorded items.
def display_items(items):
    print("\n--- All Items ---")
    if len(items) == 0:
        print("No items recorded yet. Choose option 1 to add one.")
        log_activity("DISPLAY_ITEMS", "No items to show")
        return
    print_table(items)
    print(f"\nTotal items: {len(items)}")
    log_activity("DISPLAY_ITEMS", f"Showed {len(items)} item(s)")

    #F3: Searching items.
def search_items(items):
    print("\n--- Search by Name ---")
    if len(items) == 0:
        print("No items recorded yet.")
        log_activity("SEARCH_ITEMS", "No items to search")
        return

    keyword = get_text("Enter part of the item name: ").lower()

    matches = []
    for item in items:
        if keyword in item["item_name"].lower():
            matches.append(item)

    log_activity("SEARCH_ITEMS", f"Keyword '{keyword}' -> {len(matches)} match(es)")

    if len(matches) == 0:
        print(f"No items found containing '{keyword}'.")
    else:
        print(f"\nFound {len(matches)} match(es):\n")
        print_table(matches)

    #F4: Updating the item status
def update_status(items):
    print("\n--- Update Item Status ---")
    if len(items) == 0:
        print("No items recorded yet.")
        log_activity("UPDATE_STATUS", "No items to update")
        return

    print_table(items)
    item_id = get_whole_number("\nEnter the ID of the item to update (e.g., 001): ")
    item = find_item(items, item_id)

    if item is None:
        print(f"No item with ID {format_id(item_id)} was found.")
        log_activity("UPDATE_STATUS", f"Failed: no item with ID {format_id(item_id)}")
        return

    old_status = item["status"]
    print(f"\n'{item['item_name']}' is currently: {old_status}")
    new_status = choose_from_list(
        "Choose the new status:", STATUSES, allow_return=True
    )
    if new_status is None:
        log_activity("UPDATE_STATUS", f"Cancelled for ID {format_id(item_id)}")
        print("Cancelled. The status was not changed.")
        return

    item["status"] = new_status

    # pag claimed or returned matik found na. lost.csv -> found,csv if claimed or returend na ang status
    
    transferred = False
    if new_status in ("Claimed", "Returned") and item["report_type"] == "Lost":
        item["report_type"] = "Found"
        transferred = True

    save_items(items)
    log_activity(
        "UPDATE_STATUS",
        f"ID {format_id(item_id)} '{item['item_name']}': {old_status} -> {item['status']}",
    )
    print(f"Done! Status changed to {item['status']}.")

    if transferred:
        log_activity(
            "TRANSFER_ITEM",
            f"ID {format_id(item_id)} '{item['item_name']}': {LOST_FILENAME} -> {FOUND_FILENAME}",
        )
        print(f"'{item['item_name']}' was moved from lost.csv to found.csv.")

    #F5: delete an item/s
def delete_item(items):
    print("\n--- Delete an Item ---")
    if len(items) == 0:
        print("No items recorded yet.")
        log_activity("DELETE_ITEM", "No items to delete")
        return

    print_table(items)
    item_id = get_whole_number("\nEnter the ID of the item to delete (e.g., 001): ")
    item = find_item(items, item_id)

    if item is None:
        print(f"No item with ID {format_id(item_id)} was found.")
        log_activity("DELETE_ITEM", f"Failed: no item with ID {format_id(item_id)}")
        return

    answer = input(f"Delete '{item['item_name']}'? (y/n): ").strip().lower()
    if answer == "y":
        items.remove(item)
        save_items(items)
        log_activity("DELETE_ITEM", f"Deleted ID {format_id(item_id)} '{item['item_name']}'")
        print("Item deleted.")
    else:
        log_activity(
            "DELETE_ITEM", f"Cancelled for ID {format_id(item_id)} '{item['item_name']}'"
        )
        print("Cancelled. Nothing was deleted.")

    #F6: displaying summary.
def show_summary(items):
    print("\n--- Summary ---")
    if len(items) == 0:
        print("No items recorded yet.")
        log_activity("SHOW_SUMMARY", "No items to summarize")
        return

    lost_count = 0
    found_count = 0
    open_value = 0.0
    status_counts = {}    
    location_counts = {}  

    for item in items:
        if item["report_type"] == "Lost":
            lost_count += 1
        else:
            found_count += 1

        status = item["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

        place = item["location"].lower()
        location_counts[place] = location_counts.get(place, 0) + 1

        if status == "Open":
            open_value += item["estimated_value"]

    top_place = ""
    top_count = 0
    for place in location_counts:
        if location_counts[place] > top_count:
            top_place = place
            top_count = location_counts[place]

    print(f"Total items:       {len(items)}")
    print(f"Lost reports:      {lost_count}")
    print(f"Found reports:     {found_count}")
    print("By status:")
    for status in status_counts:
        print(f"  {status:<10} {status_counts[status]}")
    print(f"Value of Open items: PHP {open_value:,.2f}")
    print(f"Busiest location:  {top_place.title()} ({top_count} item(s))")
    log_activity("SHOW_SUMMARY", f"Summary shown for {len(items)} item(s)")


banner = ("""
▄▄ ▄▄  ▄▄▄  ▄▄ ▄▄ ▄▄▄▄   ▄▄▄ ▀ ▄▄▄▄   ▄▄     ▄▄▄   ▄▄▄▄ ▄▄▄▄▄▄    ▄▄▄  ▄▄  ▄▄ ▄▄▄▄    ▄▄▄▄▄  ▄▄▄  ▄▄ ▄▄ ▄▄  ▄▄ ▄▄▄▄  
██▄█▀ ██▀██ ▀███▀ ██▀██ ██▀██ ███▄▄   ██    ██▀██ ███▄▄   ██     ██▀██ ███▄██ ██▀██   ██▄▄  ██▀██ ██ ██ ███▄██ ██▀██ 
██ ██ ██▀██   █   ████▀ ▀███▀ ▄▄██▀   ██▄▄▄ ▀███▀ ▄▄██▀   ██     ██▀██ ██ ▀██ ████▀   ██    ▀███▀ ▀███▀ ██ ▀██ ████▀ 
""")



# MENU AND MAIN PROGRAM

def clear_screen():
    # to clear screen 
    os.system("cls" if os.name == "nt" else "clear")


def show_menu():
    print("=" * 117)
    print(banner)
    print("=" * 117)
    print("          LOST AND FOUND")
    print("==============================================")
    print("  1. Add an item")
    print("  2. Show all items")
    print("  3. Search by name")
    print("  4. Update an item's status")
    print("  5. Delete an item")
    print("  6. Show summary")
    print("  7. Exit")
    print("------------------------------")


def main():
    items = load_items()
    log_activity(
        "PROGRAM_START",
        f"Loaded {len(items)} item(s) from {LOST_FILENAME} and {FOUND_FILENAME}",
    )
    print("Welcome to the Campus Lost and Found Manager!")
    print(f"Loaded {len(items)} item(s) from {LOST_FILENAME} and {FOUND_FILENAME}.")

    while True:
        show_menu()
        choice = input("Choose an option (1-7): ").strip()

        clear_screen()  

        if choice == "1":
            add_item(items)
        elif choice == "2":
            display_items(items)
        elif choice == "3":
            search_items(items)
        elif choice == "4":
            update_status(items)
        elif choice == "5":
            delete_item(items)
        elif choice == "6":
            show_summary(items)
        elif choice == "7":
            log_activity("PROGRAM_EXIT", "User exited the program")
            print("\nThank you for using Lost and Found. Goodbye!")
            break
        else:
            log_activity("INVALID_CHOICE", f"User typed '{choice}'")
            print("\nInvalid choice. Please type a number from 1 to 7.")

        
        input("\nPress Enter to return to the menu...")
        clear_screen()  



if __name__ == "__main__":
    main()