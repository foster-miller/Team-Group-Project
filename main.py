from prompt_toolkit.shortcuts import radiolist_dialog
from features.tasks import run_tasks_menu #added to  tie in tassk

def display_menu():
  choice = radiolist_dialog(
    title="PYTHON PHONE",
    text="Welcome to Python Phone!\n\nUse the arrow keys to navigate.",
    values=[
      ("contacts", "Contacts"),
      ("tasks", "Tasks"),
      ("internet", "Internet"),
      ("exit", "Exit")
    ]
  ).run()
  
  return choice

def contacts_menu():
  print("Opening Contacts...")
  input("Press Enter to return to the main menu.")
  
def tasks_menu():
  # print("Opening Tasks...")
  # input("Press Enter to return to the main menu.") - Xommenting these out since they kind of seemed like placeholders but we can edit later. 
  run_tasks_menu()

def internet_menu():
  print("Opening Internet...")
  input("Press Enter to return to the main menu.")

def main():
  while True:
    choice = display_menu()
    
    if choice == "contacts":
      contacts_menu()
    elif choice == "tasks":
      tasks_menu()
    elif choice == "internet":
      internet_menu()
    elif choice == "exit" or choice is None:
      print("Goodbye!")
      break
    
if __name__ == "__main__":
  main()