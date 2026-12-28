import csv
from features.task import Task
from features.sub_task import SubTask


class Tasks:
    def __init__(
        self,
        tasks_path: str | None = None,
        sub_tasks_path: str | None = None,
        tasks: list[Task] | None = None,
    ):
        self._tasks_path = tasks_path
        self._sub_tasks_path = sub_tasks_path
        self._tasks: list[Task] = []

        if tasks is not None:
            self.tasks = tasks
        elif tasks_path:
            loaded_tasks = self._load_data(tasks_path, "task")
            self.tasks = list(loaded_tasks.values())
            if sub_tasks_path:
                self._load_data(sub_tasks_path, "sub_task")

    def _auto_save(self) -> None:
        if self._tasks_path:
            self.save_data(self._tasks_path, "task")
        if self._sub_tasks_path:
            self.save_data(self._sub_tasks_path, "sub_task")

    def _attach(self, task: Task) -> None:
        task._on_change = self._auto_save
        for sub_task in task.sub_tasks:
            sub_task._on_change = self._auto_save

    @property
    def tasks(self) -> list[Task]:
        return self._tasks

    @tasks.setter
    def tasks(self, val: list[Task]):
        if not isinstance(val, list) or not all(isinstance(task, Task) for task in val):
            raise ValueError("Current tasks needs to be a list of Task objects.")
        self._tasks = list(val)
        for task in self._tasks:
            self._attach(task)

    def add_task(self, task: Task):
        if not isinstance(task, Task):
            raise ValueError("Task must be a Task object.")
        if task not in self._tasks:
            self._attach(task)
            self._tasks.append(task)
            self._auto_save()

    def remove_task(self, task: Task):
        self._tasks.remove(task)
        for sub_task in task.sub_tasks:
            sub_task._on_change = None
        task._on_change = None
        task.sub_tasks.clear()
        self._auto_save()

    def get_task(self, name: str) -> Task | None:
        target = name.strip().title()
        for task in self._tasks:
            if task.name == target:
                return task
        return None

    def list_tasks(self) -> list[str]:
        return [task.name for task in self._tasks]

    def update_task(self, current_task: str, revised_task: str):
        task = self.get_task(current_task)
        if task:
            task.rename_task(revised_task)

    def _load_data(self, path: str, data_type: str) -> dict:
        container = {}
        saved_paths = (self._tasks_path, self._sub_tasks_path)
        self._tasks_path = None
        self._sub_tasks_path = None
        try:
            with open(path, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                if data_type == "task":
                    Task.last_id = 0 # editing after bug surfaced - we need to reset last_id so reopening the tasks menu doesn't clash with old Ids
                    for row in sorted(reader, key=lambda r: int(r["id"])):
                        new_inst = Task.create_task(row)
                        container[new_inst.id] = new_inst
                        Task.last_id = new_inst.id
                elif data_type == "sub_task":
                    for row in reader:
                        parent_id = int(row["parent_task_id"])
                        parent = next(
                            (task for task in self._tasks if task.id == parent_id),
                            None,
                        )
                        if parent is None:
                            raise ValueError(f"Unknown parent_task_id: {parent_id}")
                        raw_completed = row["completed"].strip()
                        if raw_completed not in {"True", "False"}:
                            raise ValueError(f"Invalid completed flag: {raw_completed!r}")
                        new_inst = SubTask(name=row["name"], parent_task=parent)
                        if raw_completed == "True":
                            new_inst.mark_complete()
                        parent.add_sub_task(new_inst)
                        container[new_inst.name] = new_inst
                else:
                    raise ValueError(f"Unsupported data type: {data_type}")
        finally:
            self._tasks_path, self._sub_tasks_path = saved_paths
        return container

    def save_data(self, path: str, data_type: str) -> None:
        with open(path, mode="w", newline="", encoding="utf-8") as csvfile:
            if data_type == "task":
                writer = csv.DictWriter(csvfile, fieldnames=["id", "name"])
                writer.writeheader()
                for task in self._tasks:
                    writer.writerow({"id": task.id, "name": task.name})
            elif data_type == "sub_task":
                writer = csv.DictWriter(
                    csvfile, fieldnames=["name", "parent_task_id", "completed"]
                )
                writer.writeheader()
                for task in self._tasks:
                    for sub_task in task.sub_tasks:
                        writer.writerow(
                            {
                                "name": sub_task.name,
                                "parent_task_id": task.id,
                                "completed": sub_task.completed,
                            }
                        )
            else:
                raise ValueError(f"Unsupported data type: {data_type}")

# Addeing this to load both CSV files into the Tasks manager and keep the submenu looping until the user backs out to main.py
def run_tasks_menu() -> None:
    manager = Tasks(
        tasks_path="data/tasks.csv",
        sub_tasks_path="data/sub_tasks.csv",
    )

    while True:
        print("\n=== Tasks Menu ===")
        print("1. View tasks & sub-tasks")
        print("2. Add a task")
        print("3. Rename a task")
        print("4. Delete a task")
        print("5. Back to main menu")

        choice = input("Choose an option: ").strip()

        # Loop through loaded Task objects and rely on each Task __str__ to print its sub-staks too
        if choice == "1":
            if not manager.tasks:
                print("No tasks found.")
            else:
                for task in manager.tasks:
                    print(f"\n{task}")

        # to build a new Task via create_task so it gets the next auto-incremented ID before saving to CSV
        elif choice == "2":
            name = input("New task name: ").strip()
            if name:
                new_task = Task.create_task({"name": name})
                manager.add_task(new_task)
                print(f"Added task: {new_task.name}")
            else:
                print("Task name cannot be empty.")

        # so we cab rename matches via title case inside update_task and calls _auto_save directly since Task rename does not trigger it yet
        elif choice == "3":
            current = input("Current task name: ").strip()
            revised = input("New task name: ").strip()
            if current and revised:
                manager.update_task(current, revised)
                manager._auto_save()
            else:
                print("Both names are required.")

        # to look up the Task object first so remove_task can clear its sub-tasks and rewrite both CSV files
        elif choice == "4":
            name = input("Task name to delete: ").strip()
            task = manager.get_task(name)
            if task:
                manager.remove_task(task)
                print(f"Deleted task: {name}")
            else:
                print("Task not found.")

        # and to break out of this loop to return control back to the main menu in main.py
        elif choice == "5":
            break
        else:
            print("Invalid option. Please choose 1-5.")