import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# ================= DATABASE =================
conn = sqlite3.connect("crime_system.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    crime_type TEXT,
    description TEXT,
    location TEXT,
    date TEXT,
    status TEXT
)
""")

conn.commit()

# ================= MAIN WINDOW =================
root = tk.Tk()
root.title("Online Crime Reporting System")
root.geometry("600x500")

# ================= FUNCTIONS =================

def register():
    username = entry_user.get()
    password = entry_pass.get()

    if username == "" or password == "":
        messagebox.showerror("Error", "All fields are required")
        return

    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?,?)",
                       (username, password))
        conn.commit()
        messagebox.showinfo("Success", "Registration Successful")
    except:
        messagebox.showerror("Error", "Username already exists")


def login():
    username = entry_user.get()
    password = entry_pass.get()

    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                   (username, password))
    data = cursor.fetchone()

    if data:
        messagebox.showinfo("Success", "Login Successful")
        open_dashboard(username)
    else:
        messagebox.showerror("Error", "Invalid Credentials")


def open_dashboard(username):
    dash = tk.Toplevel()
    dash.title("User Dashboard")
    dash.geometry("600x500")

    tk.Label(dash, text=f"Welcome {username}", font=("Arial", 14)).pack(pady=10)

    tk.Button(dash, text="File Complaint", width=20,
              command=lambda: file_complaint(username)).pack(pady=10)

    tk.Button(dash, text="Track Complaint", width=20,
              command=lambda: track_complaint(username)).pack(pady=10)


def file_complaint(username):
    comp = tk.Toplevel()
    comp.title("File Complaint")
    comp.geometry("400x400")

    tk.Label(comp, text="Crime Type").pack()
    crime_entry = tk.Entry(comp)
    crime_entry.pack()

    tk.Label(comp, text="Description").pack()
    desc_entry = tk.Entry(comp)
    desc_entry.pack()

    tk.Label(comp, text="Location").pack()
    loc_entry = tk.Entry(comp)
    loc_entry.pack()

    def submit():
        crime = crime_entry.get()
        desc = desc_entry.get()
        loc = loc_entry.get()
        date = datetime.now().strftime("%Y-%m-%d")
        status = "Pending"

        cursor.execute("""
        INSERT INTO complaints (username, crime_type, description, location, date, status)
        VALUES (?,?,?,?,?,?)
        """, (username, crime, desc, loc, date, status))

        conn.commit()
        messagebox.showinfo("Success", "Complaint Submitted")
        comp.destroy()

    tk.Button(comp, text="Submit", command=submit).pack(pady=20)


def track_complaint(username):
    track = tk.Toplevel()
    track.title("Track Complaint")
    track.geometry("500x400")

    cursor.execute("SELECT id, crime_type, status FROM complaints WHERE username=?",
                   (username,))
    records = cursor.fetchall()

    for rec in records:
        tk.Label(track, text=f"ID: {rec[0]} | Crime: {rec[1]} | Status: {rec[2]}").pack()


# ================= ADMIN PANEL =================

def admin_panel():
    admin = tk.Toplevel()
    admin.title("Admin Panel")
    admin.geometry("600x500")

    cursor.execute("SELECT * FROM complaints")
    records = cursor.fetchall()

    for rec in records:
        tk.Label(admin, text=f"ID:{rec[0]} | User:{rec[1]} | Crime:{rec[2]} | Status:{rec[6]}").pack()

    tk.Label(admin, text="Enter Complaint ID to Update").pack()
    id_entry = tk.Entry(admin)
    id_entry.pack()

    tk.Label(admin, text="New Status").pack()
    status_entry = tk.Entry(admin)
    status_entry.pack()

    def update_status():
        cid = id_entry.get()
        new_status = status_entry.get()

        cursor.execute("UPDATE complaints SET status=? WHERE id=?",
                       (new_status, cid))
        conn.commit()
        messagebox.showinfo("Success", "Status Updated")
        admin.destroy()

    tk.Button(admin, text="Update Status", command=update_status).pack(pady=10)


# ================= LOGIN SCREEN =================

tk.Label(root, text="Online Crime Reporting System", font=("Arial", 16)).pack(pady=20)

tk.Label(root, text="Username").pack()
entry_user = tk.Entry(root)
entry_user.pack()

tk.Label(root, text="Password").pack()
entry_pass = tk.Entry(root, show="*")
entry_pass.pack()

tk.Button(root, text="Register", width=15, command=register).pack(pady=5)
tk.Button(root, text="Login", width=15, command=login).pack(pady=5)
tk.Button(root, text="Admin Panel", width=15, command=admin_panel).pack(pady=5)

root.mainloop()