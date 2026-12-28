class SubTask:
    def __init__(self, name: str, parent_task):
        self.name = name
        self.parent_task = parent_task
        self.completed = False

    def __str__(self) -> str:
        status = "done" if self.completed else "pending"
        return f"{self.name}: {status}"

    def info(self) -> dict:
        return {
            "name": self.name,
            "completed": self.completed,
        }

    def rename(self, new_name: str):
        if not isinstance(new_name, str) or not new_name.strip():
            raise ValueError("Sub-task name must be a non-empty string.")
        self.name = new_name.strip()
        print("Sub-task successfully updated.")

    def mark_complete(self):
        self.completed = True

    def mark_incomplete(self):
        self.completed = False

    def delete(self):
        self.parent_task.delete_sub_task(self)