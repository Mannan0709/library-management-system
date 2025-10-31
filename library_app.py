import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from datetime import date, timedelta

# ---------- CONFIG ----------
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASS = 'root'  # <-- Change this to your actual MySQL password
DB_NAME = 'library_db'
# ----------------------------

def get_connection():
    try:
        return pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor
        )
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not connect to database:\n{e}")
        raise SystemExit

# ---------- Database helpers ----------
def add_book(title, author, publisher, year, isbn, copies):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO books (title, author, publisher, year_published, isbn, total_copies, available_copies)
                VALUES (%s,%s,%s,%s,%s,%s,%s)""", (title, author, publisher, year, isbn, copies, copies))
        conn.commit()
    finally:
        conn.close()

def list_books():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM books ORDER BY title")
            return cur.fetchall()
    finally:
        conn.close()

def add_member(name, email, phone):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO members (name, email, phone) VALUES (%s,%s,%s)", (name, email, phone))
        conn.commit()
    finally:
        conn.close()

def list_members():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM members ORDER BY name")
            return cur.fetchall()
    finally:
        conn.close()

# ---------- GUI ----------
class LibraryGUI:
    def __init__(self, root):
        self.root = root
        root.title("Library Management System")
        root.geometry("1000x620")
        nb = ttk.Notebook(root)
        nb.pack(fill='both', expand=True, padx=8, pady=8)

        # Tabs
        self.tab_books = ttk.Frame(nb); nb.add(self.tab_books, text="Books")
        self.tab_members = ttk.Frame(nb); nb.add(self.tab_members, text="Members")
        self.tab_issue = ttk.Frame(nb); nb.add(self.tab_issue, text="Issue / Return")
        self.tab_reports = ttk.Frame(nb); nb.add(self.tab_reports, text="Reports")

        # Build tabs
        self.build_books_tab(self.tab_books)
        self.build_members_tab(self.tab_members)
        self.build_issue_tab(self.tab_issue)
        self.build_reports_tab(self.tab_reports)

        # Initial refresh
        self.refresh_books_tree()
        self.refresh_members_tree()
        self.refresh_issued_tree()

    # --- BOOKS TAB ---
    def build_books_tab(self, frame):
        tk.Label(frame, text="Title:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.title_entry = tk.Entry(frame); self.title_entry.grid(row=0, column=1)
        tk.Label(frame, text="Author:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.author_entry = tk.Entry(frame); self.author_entry.grid(row=1, column=1)
        tk.Label(frame, text="Publisher:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.publisher_entry = tk.Entry(frame); self.publisher_entry.grid(row=2, column=1)
        tk.Label(frame, text="Year:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.year_entry = tk.Entry(frame); self.year_entry.grid(row=3, column=1)
        tk.Label(frame, text="ISBN:").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        self.isbn_entry = tk.Entry(frame); self.isbn_entry.grid(row=4, column=1)
        tk.Label(frame, text="Copies:").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        self.copies_entry = tk.Entry(frame); self.copies_entry.grid(row=5, column=1)

        tk.Button(frame, text="Add Book", command=self.add_book_action).grid(row=6, column=0, columnspan=2, pady=10)

        self.tree_books = ttk.Treeview(frame, columns=("ID","Title","Author","Publisher","Year","ISBN","Total","Available"), show="headings")
        for col in self.tree_books["columns"]:
            self.tree_books.heading(col, text=col)
        self.tree_books.grid(row=7, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

    def add_book_action(self):
        try:
            add_book(
                self.title_entry.get(),
                self.author_entry.get(),
                self.publisher_entry.get(),
                int(self.year_entry.get()),
                self.isbn_entry.get(),
                int(self.copies_entry.get())
            )
            messagebox.showinfo("Success", "Book added successfully!")
            self.refresh_books_tree()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add book:\n{e}")

    def refresh_books_tree(self):
        rows = list_books()
        self.tree_books.delete(*self.tree_books.get_children())
        for r in rows:
            self.tree_books.insert("", "end", values=(r['book_id'], r['title'], r['author'], r['publisher'],
                                                      r['year_published'], r['isbn'], r['total_copies'], r['available_copies']))

    # --- MEMBERS TAB ---
    def build_members_tab(self, frame):
        tk.Label(frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.member_name = tk.Entry(frame); self.member_name.grid(row=0, column=1)
        tk.Label(frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.member_email = tk.Entry(frame); self.member_email.grid(row=1, column=1)
        tk.Label(frame, text="Phone:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.member_phone = tk.Entry(frame); self.member_phone.grid(row=2, column=1)

        tk.Button(frame, text="Add Member", command=self.add_member_action).grid(row=3, column=0, columnspan=2, pady=10)

        self.tree_members = ttk.Treeview(frame, columns=("ID","Name","Email","Phone"), show="headings")
        for col in self.tree_members["columns"]:
            self.tree_members.heading(col, text=col)
        self.tree_members.grid(row=4, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

    def add_member_action(self):
        try:
            add_member(
                self.member_name.get(),
                self.member_email.get(),
                self.member_phone.get()
            )
            messagebox.showinfo("Success", "Member added successfully!")
            self.refresh_members_tree()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add member:\n{e}")

    def refresh_members_tree(self):
        rows = list_members()
        self.tree_members.delete(*self.tree_members.get_children())
        for r in rows:
            self.tree_members.insert("", "end", values=(r['member_id'], r['name'], r['email'], r['phone']))

    # --- ISSUE TAB ---
    def build_issue_tab(self, frame):
        tk.Label(frame, text="(Future: Issue / Return Functionality Coming Soon)").pack(pady=40)

    def refresh_issued_tree(self):
        pass  # Placeholder

    # --- REPORTS TAB ---
    def build_reports_tab(self, frame):
        tk.Label(frame, text="(Reports Coming Soon)").pack(pady=50)

# ---------- MAIN ----------
if __name__ == "__main__":
    print("Starting Library Management App...")
    root = tk.Tk()
    app = LibraryGUI(root)
    root.mainloop()
