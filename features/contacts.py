import csv 
from pathlib import Path

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data" 
CONTACTS_FILE = DATA_FOLDER / "contacts.csv"

FIELDNAMES = ["id", "first_name", "last_name", "phone", "email"] # defines csv column headers


def initialize_contacts():
    if not DATA_FOLDER.exists():
        DATA_FOLDER.mkdir()
        
    if not CONTACTS_FILE.exits():
        with CONTACTS_FILE.open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(FIELDNAMES)