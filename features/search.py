# These will be the builtin Python tools we need so we don't have to install anything extra
import csv  # built-in module for reading and writing CSV files
import os  # lets us check if folders or files exist and create them if they don't
import urllib.parse  # safely turns spaces and special characters into URL-friendly text
import webbrowser  # opens links in the user's default browser
from datetime import datetime  # gives us the current date and time for search history

# defalut path where we'll save search history (passing it as a default parameter
# also lets us swap in a temp file later when we test with pytest)
DEFAULT_HISTORY_FILE = "data/search_history.csv"


def build_search_url(query: str) -> str:
    # strip extra spaces, then encode the text so spaces become '+' and special chars don't break the URL - allegedly
    encoded = urllib.parse.quote_plus(query.strip())
    return f"https://www.google.com/search?q={encoded}"


def save_search(query: str, url: str, filepath: str = DEFAULT_HISTORY_FILE) -> None:
    # make sure the 'data/' folder exists before trying to open or create the CSV inside it
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    # check if the file already exists so we only write the column headers once
    file_exists = os.path.isfile(filepath)

    # open in append mode ("a") so each new search adds a row instead of wiping old ones
    # newline="" prevents blank extra rows in Python's csv module
    with open(filepath, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["timestamp", "query", "url"])
        if not file_exists:
            writer.writeheader()
        # grab the current timestamp and write the new search row as a dictionary
        writer.writerow({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "query": query.strip(),
            "url": url,
        })


def load_history(filepath: str = DEFAULT_HISTORY_FILE) -> list[dict]:
    # if nobody has searched yet and the file isn't there, just return an empty list instead of crashing
    if not os.path.isfile(filepath):
        return []
    # read each row into a dictionary using the CSV headers as keys
    with open(filepath, mode="r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def clear_history(filepath: str = DEFAULT_HISTORY_FILE) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    # open in write mode ("w") to wipe the old rows, then put the empty headers back in
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["timestamp", "query", "url"])
        writer.writeheader()


def perform_search(query: str, filepath: str = DEFAULT_HISTORY_FILE, open_browser: bool = True) -> str:
    # tie the helpers together by building the link, logging it to CSV, then opening the browser
    url = build_search_url(query)
    save_search(query, url, filepath=filepath)
    # open_browser=Flase makes this easy to test in pytest without popping up browser tabs
    if open_browser:
        webbrowser.open(url)
    return url


def run_search_menu() -> None:
    # This is the single entry point that Foster will import and call from main.py - or whomever. 
    while True:
        print("\n--- Internet Search ---")
        print("1. Search the web")
        print("2. View search history")
        print("3. Clear search history")
        print("4. Back to main menu")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            query = input("Enter search query: ").strip()
            if not query:
                print("Query cannot be empty.")
                continue
            # calls perform_search(), which handles building the URL, saving it, and opening the browser
            url = perform_search(query)
            print(f"Opened in browser: {url}")
        elif choice == "2":
            # pull saved rows from load_history() and number them starting at 1
            history = load_history()
            if not history:
                print("No search history yet.")
            else:
                for i, entry in enumerate(history, start=1):
                    print(f"{i}. [{entry['timestamp']}] {entry['query']} -> {entry['url']}")
        elif choice == "3":
            clear_history()
            print("Search history cleared.")
        elif choice == "4":
            # break out of this loop to return control back to Foster's main menu
            break
        else:
            print("Invalid option. Try 1-4.")