import pytest
from features.task import Task
from features.sub_task import SubTask
from features.tasks import Tasks


# reset last_id before each test so ids dont bleed over between runs
@pytest.fixture(autouse=True)
def reset_last_id():
    Task.last_id = 0
    yield
    Task.last_id = 0


# create empty csv files with headers since _load_data expects them to exist
def make_empty_csvs(tmp_path):
    tasks_file = tmp_path / "tasks.csv"
    sub_tasks_file = tmp_path / "sub_tasks.csv"
    tasks_file.write_text("id,name\n", encoding="utf-8")
    sub_tasks_file.write_text("name,parent_task_id,completed\n", encoding="utf-8")
    return str(tasks_file), str(sub_tasks_file)


def test_add_task_persists_to_csv(tmp_path):
    tasks_file, sub_tasks_file = make_empty_csvs(tmp_path)

    manager = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    new_task = Task.create_task({"name": "buy groceries"})
    manager.add_task(new_task)

    # reload from disk to make sure it actually wrote to csv
    reloaded = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    assert reloaded.list_tasks() == ["Buy Groceries"]


def test_rename_task_triggers_auto_save(tmp_path):
    tasks_file, sub_tasks_file = make_empty_csvs(tmp_path)

    manager = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    task = Task.create_task({"name": "clean garage"})
    manager.add_task(task)

    # relies on the _on_change hook inside rename_task
    manager.update_task("clean garage", "organize garage")

    reloaded = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    assert reloaded.list_tasks() == ["Organize Garage"]


def test_sub_task_auto_save_and_complete(tmp_path):
    tasks_file, sub_tasks_file = make_empty_csvs(tmp_path)

    manager = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    task = Task.create_task({"name": "ship project"})
    manager.add_task(task)

    sub = SubTask(name="Run pytest", parent_task=task)
    task.add_sub_task(sub)
    sub.mark_complete()

    reloaded = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    loaded_sub = reloaded.tasks[0].sub_tasks[0]
    assert loaded_sub.name == "Run pytest"
    assert loaded_sub.completed is True


def test_remove_task_clears_sub_tasks_from_csv(tmp_path):
    tasks_file, sub_tasks_file = make_empty_csvs(tmp_path)

    manager = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    task = Task.create_task({"name": "temp task"})
    manager.add_task(task)
    sub = SubTask(name="temp sub", parent_task=task)
    task.add_sub_task(sub)

    manager.remove_task(task)

    reloaded = Tasks(tasks_path=tasks_file, sub_tasks_path=sub_tasks_file)
    assert reloaded.tasks == []