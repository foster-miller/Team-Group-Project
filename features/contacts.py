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
        
        print("Contact created successfully.")
        
def read_contacts():
    initialize_contacts()
    contacts = []
    
    with CONTACTS_FILE.open("r", newline="") as file:
        reader = csv.DictReader(file)
        
        for contact in reader:
            contacts.append(contact)
    return contacts
            
            
def save_contacts(contacts):
    with CONTACTS_FILE.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(contacts)
        
def update_contact(contact_id, first_name, last_name, phone):
    contacts = read_contacts()
    
    for contact in contacts:
        if contact["id"] == contact_id:
            contact["first_name"] = first_name
            contact["last_name"] = last_name
            contact["phone"] = phone
            
            save_contacts(contacts)
            print("Contact updated successfully.")
            return
    print("Contact not found.")
    
def delete_contact(contact_id):
    contacts = read_contacts()

    for contact in contacts:
        if contact["id"] == contact_id:
            contacts.remove(contact)
            save_contacts(contacts)
            print("Contact deleted successfully.")
            return

    print("Contact not found.")

def contacts_menu():
    while True:
        print("\n================================")
        print("        CONTACTS MANAGER")
        print("================================")
        print("1. Create Contact")
        print("2. View Contacts")
        print("3. Update Contact")
        print("4. Delete Contact")
        print("5. Return to Main Menu")
        print("================================")

        choice = input("Select an option: ")

        if choice == "1":
            first_name = input("Enter first name: ")
            last_name = input("Enter last name: ")
            phone = input("Enter phone number: ")

            create_contacts(first_name, last_name, phone)
            
        elif choice == "2":
            contacts = read_contacts()
            
            for contact in contacts:
                print(f"{contact['id']}. {contact['first_name']} {contact['last_name']} - {contact['phone']}")
        
        elif choice == "3":
            contact_id = input("Enter contact ID: ").strip()
            first_name = input("Enter new first name: ").strip()
            last_name = input("Enter new last name: ").strip()
            phone = input("Enter new phone number: ").strip()

            if not first_name or not last_name or not phone:
                print("All fields are required.")
                continue

            update_contact(contact_id, first_name, last_name, phone)
            
        elif choice == "4":
            contact_id = input("Enter contact ID to delete: ").strip()
            confirm = input("Are you sure? (y/n): ").lower().strip()

            if confirm == "y":
                delete_contact(contact_id)
            else:
                print("Deletion cancelled.")

        elif choice == "5":
            return

        else:
            print("Invalid selection. Please try again.")
            
        
if __name__ == "__main__":
    contacts_menu()