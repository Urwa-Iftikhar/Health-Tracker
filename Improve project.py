import sqlite3
import os
from tkinter import *
from tkinter import messagebox
from datetime import datetime

# -------- Database Setup --------
db_path = os.path.abspath('health.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    calories REAL,
    water REAL,
    weight REAL
)
''')
conn.commit()
conn.close()

# -------- Health Monitor Class --------
class HealthMonitor:
    def __init__(self, master):
        self.master = master
        self.master.title("🩺 Personal Health Tracker")
        self.master.geometry("620x680")
        self.master.config(bg="#e0f7fa")  # Soft health-themed teal

        # ----- Title -----
        title = Label(master, text="🌿 Personal Health Tracker 🌿",
                      font=("Arial Rounded MT Bold", 20, "bold"),
                      bg="#e0f7fa", fg="#00796b")
        title.pack(pady=15)

        # ----- Input Frame -----
        self.input_frame = Frame(master, bg="#e0f7fa")
        self.input_frame.pack(pady=10)

        labels = ["📅 Date (YYYY-MM-DD):", "🔥 Calories:", "💧 Water Intake (ml):", "⚖ Weight (kg):"]
        self.entries = []

        for i, text in enumerate(labels):
            lbl = Label(self.input_frame, text=text, font=("Helvetica", 12, "bold"),
                        bg="#e0f7fa", fg="#004d40")
            lbl.grid(row=i, column=0, sticky=W, pady=5, padx=5)
            entry = Entry(self.input_frame, font=("Helvetica", 12))
            entry.grid(row=i, column=1, pady=5)
            self.entries.append(entry)

        self.entries[0].insert(0, datetime.today().strftime('%Y-%m-%d'))

        # ----- Buttons -----
        btn_style = {"width": 30, "font": ("Helvetica", 12, "bold"), "bd": 0, "relief": RAISED, "height":1}
        Button(master, text="✅ Add Record", bg="#26a69a", fg="white", command=self.add_record, **btn_style).pack(pady=5)
        Button(master, text="📋 View Records", bg="#29b6f6", fg="white", command=self.view_records, **btn_style).pack(pady=5)
        Button(master, text="📊 Show Summary & Diet Plan", bg="#ffb74d", fg="white", command=self.show_summary, **btn_style).pack(pady=5)
        Button(master, text="🗑️ Clear All Records", bg="#ef5350", fg="white", command=self.clear_records, **btn_style).pack(pady=5)

        # ----- Output Box -----
        lbl_out = Label(master, text="📄 Output:", font=("Helvetica", 12, "bold"), bg="#e0f7fa", fg="#004d40")
        lbl_out.pack(pady=5)
        self.output = Text(master, height=22, width=75, bg="#f1f8e9", fg="#1b5e20", font=("Consolas", 11), bd=3, relief=RIDGE)
        self.output.pack(pady=5)

    # -------- Add Record -------- defensive programming
    def add_record(self):
        try:
            date = self.entries[0].get().strip()
            calories = float(self.entries[1].get().strip())
            water = float(self.entries[2].get().strip())
            weight = float(self.entries[3].get().strip())
        except ValueError:
            messagebox.showerror("❌ Input Error", "Enter valid positive numbers!")
            return
        if calories<=0:
            messagebox.showerror("❌ Calories Error",
                                 "Calories must be positive!")
            return

        if  water <= 0 or weight <= 0:
            messagebox.showerror("❌ Input Error", "Numbers must be positive!")
            return

        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("INSERT INTO health (date, calories, water, weight) VALUES (?, ?, ?, ?)",
                  (date, calories, water, weight))
        conn.commit()
        conn.close()

        messagebox.showinfo("✅ Success", "Record added successfully!")
        for i in range(1, 4):
            self.entries[i].delete(0, END)

    # -------- View Records --------
    def view_records(self):
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT * FROM health ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()

        self.output.delete(1.0, END)
        if not rows:
            self.output.insert(END, "❌ No records found.\n")
        else:
            self.output.insert(END, "📋 All Records:\n\n")
            for row in rows:
                self.output.insert(END, f"🗓 {row[1]} | 🔥 {row[2]} cal | 💧 {row[3]} ml | ⚖ {row[4]} kg\n")

    # -------- Show Summary & Dynamic Diet Plan --------
    def show_summary(self):
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT calories, water, weight FROM health ORDER BY id DESC LIMIT 5")
        data = c.fetchall()
        conn.close()

        self.output.delete(1.0, END)
        if not data:
            self.output.insert(END, "❌ No data available.\n")
            return

        total_records = len(data)
        avg_cal = sum([r[0] for r in data]) / total_records
        avg_water = sum([r[1] for r in data]) / total_records
        avg_weight = sum([r[2] for r in data]) / total_records

        # Show summary
        self.output.insert(END, "📊 Summary Report (Last 5 Records):\n\n")
        self.output.insert(END, f"🧮 Avg Calories: {avg_cal:.2f} cal\n")
        self.output.insert(END, f"💧 Avg Water Intake: {avg_water:.2f} ml ({avg_water/1000:.2f} L)\n")
        self.output.insert(END, f"⚖ Avg Weight: {avg_weight:.2f} kg\n")
        self.output.insert(END, f"📄 Records Count: {total_records}\n\n")

        # Dynamic Diet Plan
        self.output.insert(END, "🍎 Personalized Diet Plan:\n")
        for i, record in enumerate(reversed(data), 1):
            cal, water, weight = record
            self.output.insert(END, f"\n🗓 Record {i}:\n")
            if cal < 1500:
                self.output.insert(END, "- Calories low! Eat more protein & healthy carbs.\n")
            elif cal > 2500:
                self.output.insert(END, "- Calories high! Reduce junk food & focus on veggies.\n")
            else:
                self.output.insert(END, "- Calories balanced. Maintain current diet.\n")

            if water < 2000:
                self.output.insert(END, "- Water intake low! Drink at least 2 L/day.\n")
            else:
                self.output.insert(END, "- Water intake sufficient ✅\n")

            self.output.insert(END, f"- Weight: {weight} kg\n")

    # -------- Clear Records --------
    def clear_records(self):
        confirm = messagebox.askyesno("⚠️ Confirm", "Are you sure you want to delete all records?")
        if confirm:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("DELETE FROM health")
            conn.commit()
            conn.close()
            self.output.delete(1.0, END)
            self.output.insert(END, "🗑️ All records cleared!\n")
            messagebox.showinfo("✅ Cleared", "All records deleted successfully!")

# -------- Main Program --------
if __name__ == "__main__":
    root = Tk()
    app = HealthMonitor(root)
    root.mainloop()
