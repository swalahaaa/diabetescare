import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import date


# ---------------- DATABASE ----------------

DB_NAME = "diabetescare.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def setup_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        phone TEXT,
        medical_history TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS health_records (
        record_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        record_date TEXT,
        glucose REAL,
        hba1c REAL,
        notes TEXT,
        FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
    )
    """)

    conn.commit()
    conn.close()


setup_database()


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("DiabetesCare - Patient Management System")
root.geometry("1050x700")
root.configure(bg="#eef4f8")


# ---------------- TITLE ----------------

title = tk.Label(
    root,
    text="DiabetesCare",
    font=("Arial", 26, "bold"),
    bg="#176B87",
    fg="white",
    pady=15
)
title.pack(fill="x")

subtitle = tk.Label(
    root,
    text="Diabetes Patient Record Management and Health Analysis",
    font=("Arial", 11),
    bg="#eef4f8",
    fg="#333333"
)
subtitle.pack(pady=8)


# ---------------- NOTEBOOK TABS ----------------

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=15, pady=10)

patient_tab = tk.Frame(notebook, bg="white")
health_tab = tk.Frame(notebook, bg="white")
analysis_tab = tk.Frame(notebook, bg="white")

notebook.add(patient_tab, text="Patient Registration")
notebook.add(health_tab, text="Health Records")
notebook.add(analysis_tab, text="Year-wise Analysis")


# ---------------- PATIENT REGISTRATION ----------------

tk.Label(
    patient_tab,
    text="Patient Registration",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=12)

patient_fields = {}

form = tk.Frame(patient_tab, bg="white")
form.pack(pady=5)

fields = ["Name", "Age", "Gender", "Phone", "Medical History"]

for i, field in enumerate(fields):
    tk.Label(
        form,
        text=field + ":",
        font=("Arial", 11),
        bg="white",
        width=18,
        anchor="w"
    ).grid(row=i, column=0, padx=8, pady=7)

    entry = tk.Entry(form, width=35, font=("Arial", 11))
    entry.grid(row=i, column=1, padx=8, pady=7)
    patient_fields[field] = entry


# ---------------- PATIENT LIST ----------------

tk.Label(
    patient_tab,
    text="Registered Patients",
    font=("Arial", 15, "bold"),
    bg="white"
).pack(pady=8)

search_frame = tk.Frame(patient_tab, bg="white")
search_frame.pack()

search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side="left", padx=5)

columns = ("ID", "Name", "Age", "Gender", "Phone")

patient_tree = ttk.Treeview(
    patient_tab,
    columns=columns,
    show="headings",
    height=7
)

for col in columns:
    patient_tree.heading(col, text=col)
    patient_tree.column(col, width=140)

patient_tree.pack(fill="x", padx=20, pady=10)


def refresh_patients():
    for item in patient_tree.get_children():
        patient_tree.delete(item)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT patient_id, name, age, gender, phone
        FROM patients
        ORDER BY patient_id DESC
    """)

    for row in cursor.fetchall():
        patient_tree.insert("", "end", values=row)

    conn.close()


def search_patient():
    keyword = search_entry.get().strip()

    for item in patient_tree.get_children():
        patient_tree.delete(item)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT patient_id, name, age, gender, phone
        FROM patients
        WHERE name LIKE ? OR CAST(patient_id AS TEXT) LIKE ?
    """, ("%" + keyword + "%", "%" + keyword + "%"))

    for row in cursor.fetchall():
        patient_tree.insert("", "end", values=row)

    conn.close()


tk.Button(
    search_frame,
    text="Search",
    command=search_patient
).pack(side="left", padx=5)


# ---------------- HEALTH RECORDS WIDGETS ----------------

tk.Label(
    health_tab,
    text="Add Health Record",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=15)

health_form = tk.Frame(health_tab, bg="white")
health_form.pack(pady=10)

tk.Label(
    health_form,
    text="Select Patient:",
    bg="white",
    width=18,
    anchor="w"
).grid(row=0, column=0, padx=8, pady=8)

patient_choice = ttk.Combobox(
    health_form,
    width=32,
    state="readonly"
)
patient_choice.grid(row=0, column=1, padx=8, pady=8)


tk.Label(
    health_form,
    text="Record Date:",
    bg="white",
    width=18,
    anchor="w"
).grid(row=1, column=0, padx=8, pady=8)

date_entry = tk.Entry(health_form, width=35)
date_entry.insert(0, date.today().isoformat())
date_entry.grid(row=1, column=1, padx=8, pady=8)


tk.Label(
    health_form,
    text="Glucose (mg/dL):",
    bg="white",
    width=18,
    anchor="w"
).grid(row=2, column=0, padx=8, pady=8)

glucose_entry = tk.Entry(health_form, width=35)
glucose_entry.grid(row=2, column=1, padx=8, pady=8)


tk.Label(
    health_form,
    text="HbA1c (%):",
    bg="white",
    width=18,
    anchor="w"
).grid(row=3, column=0, padx=8, pady=8)

hba1c_entry = tk.Entry(health_form, width=35)
hba1c_entry.grid(row=3, column=1, padx=8, pady=8)


tk.Label(
    health_form,
    text="Notes:",
    bg="white",
    width=18,
    anchor="w"
).grid(row=4, column=0, padx=8, pady=8)

notes_entry = tk.Entry(health_form, width=35)
notes_entry.grid(row=4, column=1, padx=8, pady=8)


# ---------------- REFRESH PATIENT DROPDOWN ----------------

def refresh_health_patients():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT patient_id, name
        FROM patients
        ORDER BY name
    """)

    patients = cursor.fetchall()
    conn.close()

    patient_list = [
        f"{patient_id} - {name}"
        for patient_id, name in patients
    ]

    patient_choice["values"] = patient_list

    if patient_list:
        current_value = patient_choice.get()

        if current_value in patient_list:
            patient_choice.set(current_value)
        else:
            patient_choice.current(0)
    else:
        patient_choice.set("")


# ---------------- HEALTH RECORD HISTORY ----------------

tk.Label(
    health_tab,
    text="Health Record History",
    font=("Arial", 15, "bold"),
    bg="white"
).pack(pady=8)

health_columns = (
    "Record ID", "Patient ID", "Date",
    "Glucose", "HbA1c", "Notes"
)

health_tree = ttk.Treeview(
    health_tab,
    columns=health_columns,
    show="headings",
    height=8
)

for col in health_columns:
    health_tree.heading(col, text=col)
    health_tree.column(col, width=130)

health_tree.pack(fill="both", expand=True, padx=15, pady=10)


def refresh_health_records():
    for item in health_tree.get_children():
        health_tree.delete(item)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT record_id, patient_id, record_date,
               glucose, hba1c, notes
        FROM health_records
        ORDER BY record_date DESC
    """)

    for row in cursor.fetchall():
        health_tree.insert("", "end", values=row)

    conn.close()


# ---------------- ADD HEALTH RECORD ----------------

def add_health_record():
    selected = patient_choice.get()

    if not selected:
        messagebox.showwarning(
            "Select Patient",
            "Please register and select a patient first."
        )
        return

    try:
        patient_id = int(selected.split(" - ", 1)[0])

        record_date = date_entry.get().strip()
        date.fromisoformat(record_date)

        glucose = float(glucose_entry.get())
        hba1c = float(hba1c_entry.get())

        if glucose <= 0 or hba1c <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Enter a valid date, positive glucose value and HbA1c value."
        )
        return

    notes = notes_entry.get().strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT patient_id FROM patients WHERE patient_id = ?",
        (patient_id,)
    )

    if cursor.fetchone() is None:
        conn.close()
        messagebox.showerror(
            "Patient Not Found",
            "Please select a registered patient."
        )
        refresh_health_patients()
        return

    cursor.execute("""
        INSERT INTO health_records
        (patient_id, record_date, glucose, hba1c, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (patient_id, record_date, glucose, hba1c, notes))

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "Health record saved successfully!"
    )

    glucose_entry.delete(0, tk.END)
    hba1c_entry.delete(0, tk.END)
    notes_entry.delete(0, tk.END)

    refresh_health_records()


tk.Button(
    health_tab,
    text="Save Health Record",
    command=add_health_record,
    bg="#176B87",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15
).pack(pady=12)


# ---------------- REGISTER PATIENT ----------------

def register_patient():
    name = patient_fields["Name"].get().strip()
    age = patient_fields["Age"].get().strip()
    gender = patient_fields["Gender"].get().strip()
    phone = patient_fields["Phone"].get().strip()
    history = patient_fields["Medical History"].get().strip()

    if not name or not age:
        messagebox.showwarning(
            "Missing Information",
            "Please enter the patient's name and age."
        )
        return

    try:
        age = int(age)

        if age <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Age",
            "Please enter a valid positive age."
        )
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO patients
        (name, age, gender, phone, medical_history)
        VALUES (?, ?, ?, ?, ?)
    """, (name, age, gender, phone, history))

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "Patient registered successfully!"
    )

    for entry in patient_fields.values():
        entry.delete(0, tk.END)

    refresh_patients()
    refresh_health_patients()
    refresh_analysis_patients()


tk.Button(
    patient_tab,
    text="Register Patient",
    command=register_patient,
    bg="#176B87",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15
).pack(pady=12)


# ---------------- DELETE PATIENT ----------------

def delete_patient():
    selected = patient_tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Patient",
            "Please select a patient first."
        )
        return

    patient_id = patient_tree.item(selected[0])["values"][0]

    if not messagebox.askyesno(
        "Confirm Delete",
        "Delete this patient and all their health records?"
    ):
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM health_records WHERE patient_id = ?",
        (patient_id,)
    )

    cursor.execute(
        "DELETE FROM patients WHERE patient_id = ?",
        (patient_id,)
    )

    conn.commit()
    conn.close()

    refresh_patients()
    refresh_health_patients()
    refresh_health_records()
    refresh_analysis_patients()

    messagebox.showinfo(
        "Deleted",
        "Patient record deleted successfully."
    )


tk.Button(
    patient_tab,
    text="Delete Selected Patient",
    command=delete_patient,
    bg="#c0392b",
    fg="white"
).pack(pady=5)


# ---------------- YEAR-WISE ANALYSIS ----------------

tk.Label(
    analysis_tab,
    text="Year-wise Health Analysis",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=15)

analysis_form = tk.Frame(analysis_tab, bg="white")
analysis_form.pack(pady=10)

tk.Label(
    analysis_form,
    text="Select Patient:",
    bg="white"
).grid(row=0, column=0, padx=8, pady=8)

analysis_patient = ttk.Combobox(
    analysis_form,
    width=30,
    state="readonly"
)
analysis_patient.grid(row=0, column=1, padx=8, pady=8)


def refresh_analysis_patients():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT patient_id, name
        FROM patients
        ORDER BY name
    """)

    patients = cursor.fetchall()
    conn.close()

    patient_list = [
        f"{patient_id} - {name}"
        for patient_id, name in patients
    ]

    analysis_patient["values"] = patient_list

    if patient_list:
        current_value = analysis_patient.get()

        if current_value in patient_list:
            analysis_patient.set(current_value)
        else:
            analysis_patient.current(0)
    else:
        analysis_patient.set("")


result_text = tk.Text(
    analysis_tab,
    height=9,
    width=90,
    font=("Arial", 11)
)
result_text.pack(padx=15, pady=10)


def year_wise_analysis():
    selected = analysis_patient.get()

    if not selected:
        messagebox.showwarning(
            "Select Patient",
            "Please select a patient."
        )
        return

    patient_id = int(selected.split(" - ", 1)[0])

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT strftime('%Y', record_date),
               COUNT(*),
               AVG(glucose),
               AVG(hba1c)
        FROM health_records
        WHERE patient_id = ?
        GROUP BY strftime('%Y', record_date)
        ORDER BY strftime('%Y', record_date)
    """, (patient_id,))

    results = cursor.fetchall()
    conn.close()

    result_text.delete("1.0", tk.END)

    if not results:
        result_text.insert(
            tk.END,
            "No health records found for this patient."
        )
        return

    result_text.insert(
        tk.END,
        "YEAR-WISE HEALTH REPORT\n\n"
    )

    for year, count, avg_glucose, avg_hba1c in results:
        result_text.insert(
            tk.END,
            f"Year: {year}\n"
            f"Number of Records: {count}\n"
            f"Average Glucose: {avg_glucose:.2f} mg/dL\n"
            f"Average HbA1c: {avg_hba1c:.2f}%\n"
            f"{'-' * 45}\n"
        )


tk.Button(
    analysis_tab,
    text="Generate Year-wise Analysis",
    command=year_wise_analysis,
    bg="#176B87",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15
).pack(pady=8)


# ---------------- CSV EXPORT ----------------

def export_csv():
    selected = analysis_patient.get()

    if not selected:
        messagebox.showwarning(
            "Select Patient",
            "Please select a patient first."
        )
        return

    patient_id = int(selected.split(" - ", 1)[0])

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT record_id, patient_id, record_date,
               glucose, hba1c, notes
        FROM health_records
        WHERE patient_id = ?
        ORDER BY record_date
    """, (patient_id,))

    records = cursor.fetchall()
    conn.close()

    if not records:
        messagebox.showinfo(
            "No Data",
            "No health records available to export."
        )
        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not filename:
        return

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Record ID", "Patient ID", "Date",
            "Glucose", "HbA1c", "Notes"
        ])

        writer.writerows(records)

    messagebox.showinfo(
        "Export Complete",
        "Health records exported successfully!"
    )


tk.Button(
    analysis_tab,
    text="Export Health Records to CSV",
    command=export_csv,
    bg="#238636",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15
).pack(pady=8)


# ---------------- AUTOMATIC TAB REFRESH ----------------

def on_tab_changed(event):
    selected_tab = notebook.tab(notebook.select(), "text")

    if selected_tab == "Health Records":
        refresh_health_patients()
        refresh_health_records()

    elif selected_tab == "Year-wise Analysis":
        refresh_analysis_patients()


notebook.bind("<<NotebookTabChanged>>", on_tab_changed)


# ---------------- START APPLICATION ----------------

refresh_patients()
refresh_health_patients()
refresh_health_records()
refresh_analysis_patients()

root.mainloop()