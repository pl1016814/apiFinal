import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import subprocess
import sys
from pathlib import Path
import urllib.request, urllib.error
import time, os

DB_PATH = Path("userinfo.db")

def hashPassword(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()
def initDB():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    
    CREATE TABLE IF NOT EXISTS userinfo
    (
        user_id
        TEXT
        NOT
        NULL,
        username
        TEXT
        NOT
        NULL,
        passwordHash
        TEXT
        NOT
        NULL,
        PRIMARY
        KEY
        (
            user_id,
            username
        )
    )
    """)
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM userinfo")
    (count,) = cur.fetchone()
    if count == 0:
        cur.execute(
            "INSERT INTO userinfo (user_id, username, passwordHash) VALUES (?, ?, ?)",
            ("1234", "admin", hashPassword("pass123"))
        )
        conn.commit()
    conn.close()
def checkCredentials(user_id: str, username: str, password: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM userinfo WHERE user_id = ? AND username = ? AND passwordHash = ? LIMIT 1", (user_id, username, hashPassword(password)))
    row = cur.fetchone()
    conn.close()
    return row is not None

API_URL = "http://127.0.0.1:5000"
API_ENTRY = Path("server.py")

def _apiIsUp() -> bool:
    try:
        with urllib.request.urlopen(API_URL + "/", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False

def ensureApiRuns() -> bool:
    if _apiIsUp():
        return True

    if not API_ENTRY.exists():
        messagebox.showerror("API not found", f"Could not find {API_ENTRY} next to login.py")
        return False

    if os.name == "nt":
        subprocess.Popen(["cmd", "/c", "start", "cmd", "/k", f"{sys.executable} {API_ENTRY}"])
    else:
        subprocess.Popen([sys.executable, str(API_ENTRY)])

    for _ in range(30):
        if _apiIsUp():
            return True
        time.sleep(0.2)

    messagebox.showerror("API unreachable", f"Could not connect to {API_URL}.")
    return False

root = tk.Tk()
root.title("Login")
root.geometry("480x240")

vUSERID = tk.StringVar()
vUSERNAME = tk.StringVar()
vPASSWORD = tk.StringVar()

def onLogin():
    uid = vUSERID.get().strip()
    usr = vUSERNAME.get().strip()
    pw = vPASSWORD.get().strip()

    if not uid or not usr or not pw:
        messagebox.showwarning("Missing Info", "Please fill in all fields.")
        return
    if checkCredentials(uid, usr, pw):
        messagebox.showinfo("Success!", "Login Successful.")
        if not ensureApiRuns():
            return
        guiPath = Path("gui.py")
        if guiPath.exists():
            subprocess.Popen([sys.executable, str(guiPath)])
        root.destroy()
    else:
        messagebox.showerror("Denied", "Wrong User ID/Username/Password combo.")
def openCreateAccount():
    win = tk.Toplevel(root)
    win.title("Create Account")
    win.transient(root)
    win.grab_set()
    win.resizable(False, False)

    v_new_uid = tk.StringVar()
    v_new_user = tk.StringVar()
    v_new_pw = tk.StringVar()
    v_new_pw2 = tk.StringVar()

    def do_create():
        uid = v_new_uid.get().strip()
        usr = v_new_user.get().strip()
        pw  = v_new_pw.get()
        pw2 = v_new_pw2.get()

        if not uid or not usr or not pw or not pw2:
            messagebox.showwarning("Missing info", "Please fill in all fields.", parent=win)
            return
        if pw != pw2:
            messagebox.showerror("Mismatch", "Passwords do not match.", parent=win)
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS userinfo (
                    user_id TEXT NOT NULL,
                    username TEXT NOT NULL,
                    passwordHash TEXT NOT NULL,
                    PRIMARY KEY (user_id, username)
                )
            """)
            conn.commit()
            cur.execute(
                "INSERT INTO userinfo (user_id, username, passwordHash) VALUES (?, ?, ?)",
                (uid, usr, hashPassword(pw))
            )
            conn.commit()
            conn.close()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Already exists",
                "That (User ID, Username) combination already exists.",
                parent=win
            )
            return

        messagebox.showinfo("Account created", "Your account was created successfully.", parent=win)

        # Auto-fill the login form with the new credentials and log in
        vUSERID.set(uid)
        vUSERNAME.set(usr)
        vPASSWORD.set(pw)
        win.destroy()
        onLogin()  # comment this out if you prefer to return to the form without auto-login

    frm = tk.Frame(win)
    frm.pack(padx=16, pady=16)

    padx, pady = 8, 6
    tk.Label(frm, text="New User ID:").grid(row=0, column=0, sticky="e", padx=padx, pady=pady)
    tk.Entry(frm, textvariable=v_new_uid).grid(row=0, column=1, sticky="we", padx=padx, pady=pady)

    tk.Label(frm, text="New Username:").grid(row=1, column=0, sticky="e", padx=padx, pady=pady)
    tk.Entry(frm, textvariable=v_new_user).grid(row=1, column=1, sticky="we", padx=padx, pady=pady)

    tk.Label(frm, text="Password:").grid(row=2, column=0, sticky="e", padx=padx, pady=pady)
    tk.Entry(frm, textvariable=v_new_pw, show="*").grid(row=2, column=1, sticky="we", padx=padx, pady=pady)

    tk.Label(frm, text="Confirm Password:").grid(row=3, column=0, sticky="e", padx=padx, pady=pady)
    tk.Entry(frm, textvariable=v_new_pw2, show="*").grid(row=3, column=1, sticky="we", padx=padx, pady=pady)

    tk.Button(frm, text="Create Account", command=do_create).grid(row=4, column=0, columnspan=2, pady=(12, 0))
    frm.columnconfigure(1, weight=1)
    win.bind("<Return>", lambda _e: do_create())


padx, pady = 8, 6
frm = tk.Frame(root)
frm.pack(expand=True, fill="both", padx=16, pady=16)
useridLabel = tk.Label(frm, text="User ID:").grid(row=0, column=0, sticky="e", padx=padx, pady=pady)
useridEntry = tk.Entry(frm, textvariable=vUSERID)
useridEntry.grid(row=0, column=1, sticky="we", padx=padx, pady=pady)
usernameLabel = tk.Label(frm, text="Username:").grid(row=1, column=0, sticky="e", padx=padx, pady=pady)
usernameEntry = tk.Entry(frm, textvariable=vUSERNAME).grid(row=1, column=1, sticky="we", padx=padx, pady=pady)
passwordLabel = tk.Label(frm, text="Password:").grid(row=2, column=0, sticky="e", padx=padx, pady=pady)
passwordEntry = tk.Entry(frm, textvariable=vPASSWORD).grid(row=2, column=1, sticky="we", padx=padx, pady=pady)
loginButton = tk.Button(frm, text="Login", command=onLogin).grid(row=3, column=0, columnspan=2, pady=(12, 0))
createAccountButton = tk.Button(frm, text="Create Account", command=openCreateAccount).grid(row=4, column=0, columnspan=2, pady=(8, 0))
frm.columnconfigure(1, weight=1)
root.bind("<Return>", lambda _e: onLogin())
initDB()
useridEntry.focus()

root.mainloop()