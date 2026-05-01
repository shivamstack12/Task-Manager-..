import psutil
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ===== APP CONFIG =====
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("1200x700")
app.title("Ultra Pro Task Manager")

# ===== DATA FOR GRAPH =====
cpu_data = []
ram_data = []

# ===== TOP FRAME =====
top_frame = ctk.CTkFrame(app)
top_frame.pack(fill="x", padx=10, pady=10)

cpu_label = ctk.CTkLabel(top_frame, text="CPU: 0%", font=("Arial", 16))
cpu_label.pack(side="left", padx=20)

ram_label = ctk.CTkLabel(top_frame, text="RAM: 0%", font=("Arial", 16))
ram_label.pack(side="left", padx=20)

# ===== GRAPH =====
fig, ax = plt.subplots()
canvas = FigureCanvasTkAgg(fig, master=app)
canvas.get_tk_widget().pack(fill="x", padx=10, pady=10)

# ===== SEARCH =====
search_var = tk.StringVar()
search_entry = ctk.CTkEntry(app, placeholder_text="Search process...", textvariable=search_var)
search_entry.pack(fill="x", padx=10, pady=10)

# ===== TABLE =====
columns = ("PID", "Name", "CPU %")
tree = ttk.Treeview(app, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200)

tree.pack(fill="both", expand=True, padx=10, pady=10)

# ===== FUNCTIONS =====
def update_data():
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory().percent

    cpu_label.configure(text=f"CPU: {cpu}%")
    ram_label.configure(text=f"RAM: {ram}%")

    cpu_data.append(cpu)
    ram_data.append(ram)

    if len(cpu_data) > 20:
        cpu_data.pop(0)
        ram_data.pop(0)

    ax.clear()
    ax.plot(cpu_data, label="CPU")
    ax.plot(ram_data, label="RAM")
    ax.legend()
    canvas.draw()

def update_table():
    for row in tree.get_children():
        tree.delete(row)

    search = search_var.get().lower()

    for proc in psutil.process_iter():
        try:
            name = proc.name()
            pid = proc.pid
            cpu_p = proc.cpu_percent(interval=0)

            if name and search in name.lower():
                tree.insert("", "end", values=(pid, name, cpu_p))

        except:
            continue

def refresh():
    update_data()
    update_table()
    app.after(2000, refresh)

def kill_process():
    selected = tree.selection()
    if selected:
        pid = tree.item(selected)["values"][0]
        try:
            psutil.Process(pid).terminate()
        except:
            pass

# ===== BUTTON =====
kill_btn = ctk.CTkButton(app, text="Kill Selected Process", command=kill_process)
kill_btn.pack(pady=10)

# ===== START =====
refresh()
app.mainloop()