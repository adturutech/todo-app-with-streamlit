# app.py
import sqlite3
from datetime import datetime
import streamlit as st

DB_PATH = "todo.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TEXT
        )"""
    )
    conn.commit()
    conn.close()

def add_task(description):
    if not description.strip():
        return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO tasks (description, completed, created_at) VALUES (?, ?, ?)",
        (description.strip(), 0, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()

def get_tasks():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, description, completed, created_at FROM tasks ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    tasks = [
        {"id": r[0], "description": r[1], "completed": bool(r[2]), "created_at": r[3]}
        for r in rows
    ]
    return tasks

def update_task_status(task_id, completed):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE tasks SET completed = ? WHERE id = ?", (1 if completed else 0, task_id))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

st.set_page_config(page_title="To-Do App (Python + Streamlit)", layout="centered")
st.title("📋 To-Do App — Python + Streamlit")
st.caption("Simple todo app untuk portfolio — SQLite dipakai untuk menyimpan data.")


init_db()

with st.form("add_task_form", clear_on_submit=True):
    new_task = st.text_input("Tambah tugas baru", placeholder="Contoh: Belajar SQL dasar")
    submitted = st.form_submit_button("Tambah")
    if submitted:
        add_task(new_task)
        st.success("Tugas berhasil ditambahkan!")
        st.experimental_rerun()


st.markdown("---")
tasks = get_tasks()

if not tasks:
    st.info("Belum ada tugas. Tambah tugas baru di atas.")
else:
    st.write(f"**{len(tasks)} tugas**")
    for t in tasks:
        cols = st.columns([0.05, 0.75, 0.2])
        checkbox_key = f"chk_{t['id']}"
        checked = st.session_state.get(checkbox_key, t["completed"])
        with cols[0]:
            val = st.checkbox("", value=checked, key=checkbox_key)
        with cols[1]:
            if t["completed"]:
                st.markdown(f"~~{t['description']}~~")
            else:
                st.markdown(t['description'])
            st.caption(f"Created: {t['created_at']}")
        with cols[2]:
            if st.button("Hapus", key=f"del_{t['id']}"):
                delete_task(t["id"])
                st.success("Tugas dihapus.")
                st.experimental_rerun()


    if st.button("Simpan perubahan status"):
        changed = False
        for t in tasks:
            key = f"chk_{t['id']}"
            new_state = st.session_state.get(key, t["completed"])
            if new_state != t["completed"]:
                update_task_status(t["id"], new_state)
                changed = True
        if changed:
            st.success("Status tugas diperbarui.")
            st.experimental_rerun()

        else:
            st.info("Tidak ada perubahan.")

st.markdown("---")
st.caption("Project sederhana: cocok untuk belajar tentang CRUD dan penyimpanan lokal menggunakan SQLite.")
