import json
import platform
from pathlib import Path

# ==============================
# MCU CHRONOLOGICAL WATCHLIST
# ==============================

watchlist = [
    "Captain America: The First Avenger",
    "Agent Carter - Season 1",
    "Agent Carter - Season 2",
    "Captain Marvel",
    "Iron Man",
    "Iron Man 2",
    "The Incredible Hulk",
    "Thor",
    "The Avengers",
    "Thor: The Dark World",
    "Iron Man 3",
    "Captain America: The Winter Soldier",
    "Guardians of the Galaxy",
    "Guardians of the Galaxy Vol. 2",
    "I Am Groot - Season 1",
    "I Am Groot - Season 2",
    "Avengers: Age of Ultron",
    "Ant-Man",
    "Captain America: Civil War",
    "Black Widow",
    "Black Panther",
    "Spider-Man: Homecoming",
    "Doctor Strange",
    "Thor: Ragnarok",
    "Ant-Man and the Wasp",
    "Avengers: Infinity War",
    "Avengers: Endgame",
    "Loki - Season 1",
    "WandaVision",
    "The Falcon and the Winter Soldier",
    "Shang-Chi and the Legend of the Ten Rings",
    "Spider-Man: Far From Home",
    "Eternals",
    "Spider-Man: No Way Home",
    "Doctor Strange in the Multiverse of Madness",
    "Hawkeye",
    "Moon Knight",
    "Black Panther: Wakanda Forever",
    "Echo",
    "She-Hulk: Attorney at Law",
    "Ms. Marvel",
    "Thor: Love and Thunder",
    "Werewolf by Night",
    "The Guardians of the Galaxy Holiday Special",
    "Ant-Man and the Wasp: Quantumania",
    "Guardians of the Galaxy Vol. 3",
    "Secret Invasion",
    "The Marvels",
    "Loki - Season 2",
    "Agatha All Along",
    "Deadpool & Wolverine",
    "Captain America: Brave New World",
    "Thunderbolts*",
]

PROGRESS_FILE = Path(__file__).with_name("mcu_progress.json")


def load_progress():
    """Load watched titles from the JSON progress file."""
    if PROGRESS_FILE.exists():
        try:
            data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return set(item for item in data if isinstance(item, str))
        except (json.JSONDecodeError, OSError):
            print("Note: Could not read saved progress. Starting with an empty watchlist.")
    return set()


watched = load_progress()


def save_progress():
    """Save watched titles to a JSON file."""
    try:
        PROGRESS_FILE.write_text(
            json.dumps(sorted(watched), indent=4), encoding="utf-8"
        )
    except OSError as error:
        print(f"Could not save progress: {error}")


def show_watchlist():
    print("\n========== MCU WATCHLIST ==========")
    for number, title in enumerate(watchlist, start=1):
        status = "[X]" if title in watched else "[ ]"
        print(f"{number:02}. {status} {title}")
    print("===================================")


def mark_watched():
    show_watchlist()
    try:
        number = int(input("\nEnter item number to toggle: "))
        if 1 <= number <= len(watchlist):
            title = watchlist[number - 1]
            if title in watched:
                watched.remove(title)
                print(f"\nRemoved from watched: {title}")
            else:
                watched.add(title)
                print(f"\nMarked as watched: {title}")
            save_progress()
        else:
            print("Invalid item number!")
    except ValueError:
        print("Please enter a valid number.")


def search_title():
    keyword = input("\nSearch MCU title: ").strip().lower()
    if not keyword:
        print("Please enter a search word.")
        return

    results = [title for title in watchlist if keyword in title.lower()]
    if results:
        print("\nSearch results:")
        for title in results:
            status = "[X]" if title in watched else "[ ]"
            print(f"{status} {title}")
    else:
        print("\nNo matching title found.")


def show_progress():
    total = len(watchlist)
    completed = sum(title in watched for title in watchlist)
    remaining = total - completed
    percentage = (completed / total * 100) if total else 0

    print("\n========== WATCH PROGRESS ==========")
    print(f"Completed: {completed}/{total}")
    print(f"Remaining: {remaining}")
    print(f"Progress:  {percentage:.1f}%")
    print("====================================")


def hardware_info():
    print("\n========== SYSTEM INFORMATION ==========")
    print("Operating System:", platform.system(), platform.release())
    print("Processor:", platform.processor() or "Not available")
    print("Architecture:", platform.machine())
    print("Python Version:", platform.python_version())
    print("========================================")


def main():
    print("""
========================================
       MARVEL CINEMATIC UNIVERSE
        CHRONOLOGICAL WATCHLIST
========================================
    """)
    hardware_info()

    while True:
        print("""
[1] View MCU Watchlist
[2] Mark Watched / Unwatched
[3] Search Movie or Series
[4] View Watch Progress
[5] Exit
        """)
        choice = input("Select an option: ").strip()

        if choice == "1":
            show_watchlist()
        elif choice == "2":
            mark_watched()
        elif choice == "3":
            search_title()
        elif choice == "4":
            show_progress()
        elif choice == "5":
            print("\nExcelsior! Thanks for using MCU Watchlist!")
            break
        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()
