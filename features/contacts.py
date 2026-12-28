import csv 
from pathlib import Path

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data" 
CONTACTS_FILE = DATA_FOLDER / "contacts.csv"

FIELDNAMES = ["id", "first_name", "last_name", "phone"] # defines csv column headers


def initialize_contacts():
    if not DATA_FOLDER.exists():
        DATA_FOLDER.mkdir()
        
    if not CONTACTS_FILE.exists():
        with CONTACTS_FILE.open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(FIELDNAMES)
            
def create_contacts(first_name, last_name, phone):
    initialize_contacts()
    next_id = 1
    
    # Loops through existing contacts & determines next available ID above highest current ID
    with CONTACTS_FILE.open("r", newline="") as file:
        for contact in csv.DictReader(file):
            contact_id = int(contact["id"])   
            if contact_id >= next_id:
                next_id = contact_id + 1
            if contact["phone"] == phone:
                print("This phone number already exists.")
            return
                
    with CONTACTS_FILE.open("a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([next_id, first_name, last_name, phone])
        
def read_contacts():
    initialize_contacts()
    contacts = []
    
    with CONTACTS_FILE.open("r", newline="") as file:
        reader = csv.DictReader(file)
        
        for contact in reader:
            contacts.append(contact)
    return contacts
            

if __name__ == "__main__":
    print(read_contacts()) 
