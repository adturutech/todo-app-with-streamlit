# tests/test_db.py
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import init_db, add_task, get_tasks, update_task_status, delete_task
import tempfile
import os
import pytest

@pytest.fixture
def temp_db(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setattr("app.DB_PATH", path)
    init_db()
    yield path
    if os.path.exists(path):
        os.remove(path)

def test_add_task(temp_db):
    add_task("Belajar Python")
    tasks = get_tasks()
    assert len(tasks) == 1
    assert tasks[0]["description"] == "Belajar Python"
    assert tasks[0]["completed"] is False

def test_update_task_status(temp_db):
    add_task("Kerjakan tugas kampus")
    tasks = get_tasks()
    task_id = tasks[0]["id"]
    update_task_status(task_id, True)
    tasks_after = get_tasks()
    assert tasks_after[0]["completed"] is True

def test_delete_task(temp_db):
    add_task("Hapus aku")
    tasks = get_tasks()
    task_id = tasks[0]["id"]
    delete_task(task_id)
    tasks_after = get_tasks()
    assert len(tasks_after) == 0
