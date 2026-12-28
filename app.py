"""Local desktop interface. Files never leave the computer."""
import csv
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from csv_cleaner import clean, export, read_headers


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Offline CSV Cleaner")
        self.geometry("680x440")
        self.path = None
        self.result = None
        self.status = tk.StringVar(value="Choose a UTF-8 CSV file to begin.")
        self.key = tk.StringVar()
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Offline CSV Cleaner", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Trim fields and remove repeated keys. Your original file stays unchanged.").pack(anchor="w", pady=8)
        ttk.Button(frame, text="1. Choose CSV", command=self.choose).pack(anchor="w", pady=6)
        ttk.Label(frame, text="2. Duplicate key column").pack(anchor="w")
        self.columns = ttk.Combobox(frame, textvariable=self.key, state="readonly")
        self.columns.pack(fill="x", pady=4)
        ttk.Button(frame, text="3. Preview cleanup", command=self.preview).pack(anchor="w", pady=6)
        ttk.Label(frame, textvariable=self.status, wraplength=620).pack(anchor="w", pady=6)
        self.preview_text = tk.Text(frame, height=7, state="disabled")
        self.preview_text.pack(fill="both", expand=True)
        self.save_button = ttk.Button(frame, text="4. Save cleaned CSV", command=self.save, state="disabled")
        self.save_button.pack(anchor="w", pady=8)
        self.columns.bind("<<ComboboxSelected>>", lambda _: self.invalidate())

    def invalidate(self):
        self.result = None
        self.save_button.configure(state="disabled")

    def choose(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            headers = read_headers(path)
            if not headers or any(not h for h in headers) or len(set(headers)) != len(headers):
                raise ValueError("Column names must be nonempty and unique.")
        except (OSError, UnicodeError, ValueError, csv.Error) as exc:
            messagebox.showerror("Cannot open CSV", str(exc))
            return
        self.path = Path(path)
        self.invalidate()
        self.columns.configure(values=headers)
        self.key.set("")
        self.status.set(f"{self.path.name} selected. Choose the column that identifies a record.")

    def preview(self):
        if not self.path:
            return
        try:
            with self.path.open(encoding="utf-8-sig", newline="") as source:
                self.result = clean(source.read(), self.key.get())
            headers, rows, stats = self.result
            self.status.set(f"Kept {stats['kept']} rows; removed {stats['duplicates_removed']} duplicates; kept {stats['blank_keys_kept']} blank keys.")
            self.preview_text.configure(state="normal")
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("end", "\n".join(" | ".join(row) for row in [headers] + rows[:8]))
            self.preview_text.configure(state="disabled")
            self.save_button.configure(state="normal")
        except (OSError, UnicodeError, ValueError, csv.Error) as exc:
            self.invalidate()
            messagebox.showerror("Cannot clean CSV", str(exc))

    def save(self):
        if not self.result:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=self.path.stem + "-clean.csv",
                                             filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        if Path(path).resolve() == self.path.resolve():
            messagebox.showerror("Original protected", "Choose a different output file.")
            return
        try:
            headers, rows, _ = self.result
            with open(path, "w", encoding="utf-8-sig", newline="") as output:
                output.write(export(headers, rows))
            messagebox.showinfo("Saved", "Cleaned CSV saved.")
        except OSError as exc:
            messagebox.showerror("Cannot save", str(exc))


if __name__ == "__main__":
    App().mainloop()
