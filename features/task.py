from features.sub_task import SubTask


class Task:
    last_id = 0

    def __init__(self, id: int | str, name: str, sub_tasks: list[SubTask] | None = None):
        self.id = int(id) if isinstance(id, str) and id.isnumeric() else id
        self.name = name
        self.sub_tasks = sub_tasks if sub_tasks is not None else []
        self._on_change = None # similarly adding hook that Tasks attaches later so changes save straight to CSV

    @classmethod
    def generate_id(cls, input_id: str | None = None) -> int:
        if input_id is None:
            cls.last_id += 1
        elif (
            not isinstance(input_id, str)
            or not input_id.isnumeric()
            or int(input_id) <= cls.last_id
        ):
            raise ValueError(
                f"ID must be unique, numeric, and > than the last assigned id of {cls.last_id}"
            )
        else:
            cls.last_id = int(input_id)

        return cls.last_id

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, val: int):
        if isinstance(val, bool) or not isinstance(val, int) or val <= 0:
            raise ValueError("ID must be a positive integer.")
        if val <= Task.last_id:
            raise ValueError(
                f"ID must be unique and > than the last assigned ID of {Task.last_id}"
            )
        Task.last_id = val
        self._id = val

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, val: str):
        if not isinstance(val, str) or not val.strip():
            raise ValueError("Task name must be a non-empty string.")
        self._name = val.strip().title()

    @property
    def sub_tasks(self) -> list[SubTask]:
        return self._sub_tasks

    @sub_tasks.setter
    def sub_tasks(self, val: list[SubTask]):
        if not isinstance(val, list) or not all(
            isinstance(sub_task, SubTask) for sub_task in val
        ):
            raise ValueError("Current sub-tasks needs to be a list of SubTask objects.")
        self._sub_tasks = list(val)

    def __str__(self) -> str:
        return f"{self.id}: {self.name} has the following sub-tasks: {self.view_task()}."

    def view_task(self) -> str:
        if not self._sub_tasks:
            return "no sub-tasks currently..."
        return ", ".join(sub_task.name for sub_task in self._sub_tasks)

    def add_sub_task(self, sub_task: SubTask):
        if not isinstance(sub_task, SubTask):
            raise ValueError("Sub-task must be a SubTask object.")
        if sub_task not in self._sub_tasks:
            self._sub_tasks.append(sub_task)
            # pass down the hook and save so new sub-tasks hit the csv right away
            sub_task._on_change = self._on_change
            if self._on_change:
                self._on_change()
            print("Sub-task added successfully.")

    def delete_sub_task(self, sub_task: SubTask):
        if sub_task in self._sub_tasks:
            self._sub_tasks.remove(sub_task)
            sub_task._on_change = None
            # trigger save after removing a sub-task
            if self._on_change:
                self._on_change()
            print("Sub-task successfully deleted.")
        else:
            raise ValueError(
                "Cannot delete a sub-task that isn't listed under this task."
            )

    @classmethod
    def create_task(cls, data_dict: dict) -> "Task":
        task_name = data_dict.get("name") or data_dict.get("task")
        raw_id = data_dict.get("id")
        # let the id setter bump last_id so it does not clash with generate_id
        task_id = raw_id if raw_id is not None else cls.last_id + 1
        return cls(
            id=task_id,
            name=task_name,
            sub_tasks=data_dict.get("sub_tasks") or [],
        )

    def rename_task(self, updated_task: str):
        self.name = updated_task
        if self._on_change:  #to call the save hook so renaming a task updates the CSV right away
            self._on_change()
        print("Task successfully updated.")