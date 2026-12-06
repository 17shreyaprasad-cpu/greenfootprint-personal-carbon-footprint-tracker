
# =============================================
# GREENFOOTPRINT - CARBON FOOTPRINT TRACKER
# =============================================

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import date


# =============================================
# DATABASE CONNECTION
# =============================================

def connect_db():

    con = mysql.connector.connect(
        host="localhost",
        user="root",
        password="system",
        database="shreya"
    )

    return con


# =============================================
# CREATE DATABASE TABLE
# =============================================

def create_table():

    con = connect_db()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS carbon_records (

            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100),
            record_date DATE,
            transport_mode VARCHAR(30),
            transport_km FLOAT,
            electricity FLOAT,
            lpg FLOAT,
            waste FLOAT,
            transport_co2 FLOAT,
            electricity_co2 FLOAT,
            lpg_co2 FLOAT,
            waste_co2 FLOAT,
            total_co2 FLOAT

        )
    """)

    con.commit()
    con.close()


# =============================================
# EMISSION FACTORS
# =============================================

transport_factors = {

    "Car": 0.192,
    "Bike": 0.103,
    "Bus": 0.089,
    "Train": 0.041,
    "Walking/Cycling": 0

}

ELECTRICITY_FACTOR = 0.71
LPG_FACTOR = 3.0
WASTE_FACTOR = 0.50


# =============================================
# CALCULATE CARBON EMISSIONS
# =============================================

def calculate():

    try:

        name = name_entry.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Please enter your name"
            )
            return

        mode = transport_box.get()

        if mode not in transport_factors:

            messagebox.showerror(
                "Error",
                "Please select transport mode"
            )
            return

        km = float(transport_entry.get())
        electricity = float(electricity_entry.get())
        lpg = float(lpg_entry.get())
        waste = float(waste_entry.get())

        # Input validation

        if min(km, electricity, lpg, waste) < 0:

            messagebox.showerror(
                "Error",
                "Values cannot be negative"
            )
            return

        if max(km, electricity, lpg, waste) > 100000:

            messagebox.showerror(
                "Error",
                "Please enter realistic values"
            )
            return

        # Calculate category emissions

        transport_co2 = km * transport_factors[mode]

        electricity_co2 = electricity * ELECTRICITY_FACTOR

        lpg_co2 = lpg * LPG_FACTOR

        waste_co2 = waste * WASTE_FACTOR

        # Calculate total emissions

        total = (
            transport_co2 +
            electricity_co2 +
            lpg_co2 +
            waste_co2
        )

        # Display total result

        result_label.config(
            text=f"Total Carbon Footprint: {total:.2f} kg CO2e"
        )

        # Category-wise breakdown

        breakdown = (
            f"Transportation: {transport_co2:.2f} kg CO2e\n"
            f"Electricity: {electricity_co2:.2f} kg CO2e\n"
            f"LPG: {lpg_co2:.2f} kg CO2e\n"
            f"Waste: {waste_co2:.2f} kg CO2e"
        )

        breakdown_label.config(text=breakdown)

        # Generate suggestions

        suggestions(
            transport_co2,
            electricity_co2,
            lpg_co2,
            waste_co2
        )

        # Draw graph

        draw_graph(
            transport_co2,
            electricity_co2,
            lpg_co2,
            waste_co2
        )

        # Store calculated data temporarily

        global calculated_data

        calculated_data = (
            name,
            mode,
            km,
            electricity,
            lpg,
            waste,
            transport_co2,
            electricity_co2,
            lpg_co2,
            waste_co2,
            total
        )

    except ValueError:

        messagebox.showerror(
            "Invalid Input",
            "Please enter valid numeric values"
        )


# =============================================
# SAVE DATA IN MYSQL
# =============================================

def save_data():

    if calculated_data is None:

        messagebox.showerror(
            "Error",
            "Please calculate emissions first"
        )
        return

    con = None

    try:

        con = connect_db()
        cur = con.cursor()

        query = """
        INSERT INTO carbon_records
        (
            username,
            record_date,
            transport_mode,
            transport_km,
            electricity,
            lpg,
            waste,
            transport_co2,
            electricity_co2,
            lpg_co2,
            waste_co2,
            total_co2
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (

            calculated_data[0],
            date.today(),
            calculated_data[1],
            calculated_data[2],
            calculated_data[3],
            calculated_data[4],
            calculated_data[5],
            calculated_data[6],
            calculated_data[7],
            calculated_data[8],
            calculated_data[9],
            calculated_data[10]

        )

        cur.execute(query, values)

        con.commit()

        messagebox.showinfo(
            "Success",
            "Carbon footprint record saved successfully!"
        )

        show_history()

        compare_records()

    except mysql.connector.Error as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )

    finally:

        if con is not None and con.is_connected():
            con.close()


# =============================================
# SMART SUSTAINABILITY SUGGESTIONS
# =============================================

def suggestions(t, e, l, w):

    categories = {

        "Transportation": t,
        "Electricity": e,
        "LPG": l,
        "Waste": w

    }

    highest = max(
        categories,
        key=categories.get
    )

    advice = {

        "Transportation":
        "Try public transport, carpooling or cycling.",

        "Electricity":
        "Switch off unused lights and use energy-efficient appliances.",

        "LPG":
        "Avoid unnecessary gas usage and use efficient cooking practices.",

        "Waste":
        "Reduce disposable products, reuse materials and recycle waste."

    }

    suggestion_label.config(
        text=(
            f"Major Emission Source: {highest}\n"
            f"Suggestion: {advice[highest]}"
        )
    )


# =============================================
# DRAW CATEGORY-WISE GRAPH
# =============================================

def draw_graph(t, e, l, w):

    graph.delete("all")

    categories = [

        ("Transport", t),
        ("Electricity", e),
        ("LPG", l),
        ("Waste", w)

    ]

    max_value = max(
        [value for name, value in categories] + [1]
    )

    graph.create_text(
        190,
        12,
        text="Carbon Emission Comparison",
        font=("Arial", 10, "bold")
    )

    for i, (name, value) in enumerate(categories):

        y = 42 + i * 36

        # Category name

        graph.create_text(
            55,
            y,
            text=name,
            font=("Arial", 8)
        )

        # Calculate bar width

        bar_width = (value / max_value) * 170

        # Draw bar

        graph.create_rectangle(
            115,
            y - 9,
            115 + bar_width,
            y + 9,
            fill="#36A269",
            outline=""
        )

        # Display value

        graph.create_text(
            315,
            y,
            text=f"{value:.2f}",
            font=("Arial", 8)
        )


# =============================================
# VIEW SAVED RECORDS
# =============================================

def show_history():

    for item in history_table.get_children():

        history_table.delete(item)

    con = None

    try:

        con = connect_db()
        cur = con.cursor()

        cur.execute("""
            SELECT id, username, record_date, total_co2
            FROM carbon_records
            ORDER BY id DESC
        """)

        records = cur.fetchall()

        for row in records:

            history_table.insert(
                "",
                tk.END,
                values=row
            )

    except mysql.connector.Error as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )

    finally:

        if con is not None and con.is_connected():
            con.close()


# =============================================
# COMPARE PREVIOUS RECORDS
# =============================================

def compare_records():

    if calculated_data is None:
        return

    name = calculated_data[0]

    con = None

    try:

        con = connect_db()
        cur = con.cursor()

        cur.execute("""
            SELECT total_co2
            FROM carbon_records
            WHERE username = %s
            ORDER BY id DESC
            LIMIT 1 OFFSET 1
        """, (name,))

        previous = cur.fetchone()

        if previous:

            old_total = previous[0]

            current_total = calculated_data[10]

            difference = current_total - old_total

            if difference > 0:

                comparison_label.config(
                    text=(
                        f"Emissions increased by "
                        f"{difference:.2f} kg CO2e."
                    )
                )

            elif difference < 0:

                comparison_label.config(
                    text=(
                        f"Great! Emissions decreased by "
                        f"{abs(difference):.2f} kg CO2e."
                    )
                )

            else:

                comparison_label.config(
                    text="Your emissions are unchanged."
                )

        else:

            comparison_label.config(
                text="Save another record to compare your progress."
            )

    except mysql.connector.Error as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )

    finally:

        if con is not None and con.is_connected():
            con.close()


# =============================================
# MAIN TKINTER WINDOW
# =============================================

root = tk.Tk()

root.title("GreenFootprint - Carbon Tracker")

# Set compact window size

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

window_width = min(900, screen_width - 60)
window_height = min(620, screen_height - 100)

# Center window

x = (screen_width - window_width) // 2
y = (screen_height - window_height) // 2

root.geometry(
    f"{window_width}x{window_height}+{x}+{y}"
)

root.minsize(760, 540)

root.configure(bg="#EAF5EC")


# =============================================
# HEADING
# =============================================

title = tk.Label(
    root,
    text="GREENFOOTPRINT",
    font=("Arial", 20, "bold"),
    bg="#EAF5EC",
    fg="#176B3A"
)

title.pack(pady=(5, 0))


subtitle = tk.Label(
    root,
    text="Personal Carbon Footprint Tracker",
    font=("Arial", 10),
    bg="#EAF5EC"
)

subtitle.pack(pady=(0, 5))


# =============================================
# MAIN CONTENT FRAME
# =============================================

main_frame = tk.Frame(
    root,
    bg="#EAF5EC"
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=3
)

main_frame.grid_columnconfigure(0, weight=1)
main_frame.grid_columnconfigure(1, weight=1)


# LEFT FRAME

left_frame = tk.Frame(
    main_frame,
    bg="#EAF5EC"
)

left_frame.grid(
    row=0,
    column=0,
    padx=8,
    pady=3,
    sticky="n"
)


# RIGHT FRAME

right_frame = tk.Frame(
    main_frame,
    bg="#EAF5EC"
)

right_frame.grid(
    row=0,
    column=1,
    padx=8,
    pady=3,
    sticky="n"
)


# =============================================
# INPUT FRAME
# =============================================

input_frame = tk.LabelFrame(
    left_frame,
    text="Enter Your Lifestyle Details",
    font=("Arial", 10, "bold"),
    bg="#EAF5EC",
    padx=10,
    pady=7
)

input_frame.pack(pady=4)


# USER NAME

tk.Label(
    input_frame,
    text="User Name:",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=0, column=0, pady=6, sticky="w")


name_entry = tk.Entry(
    input_frame,
    width=20,
    font=("Arial", 9)
)

name_entry.grid(row=0, column=1, padx=5)


# TRANSPORT MODE

tk.Label(
    input_frame,
    text="Transport Mode:",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=1, column=0, pady=6, sticky="w")


transport_box = ttk.Combobox(
    input_frame,
    values=list(transport_factors.keys()),
    state="readonly",
    width=18,
    font=("Arial", 9)
)

transport_box.grid(row=1, column=1, padx=5)

transport_box.set("Car")


# DISTANCE

tk.Label(
    input_frame,
    text="Distance Travelled (km):",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=2, column=0, pady=6, sticky="w")


transport_entry = tk.Entry(
    input_frame,
    width=20,
    font=("Arial", 9)
)

transport_entry.grid(row=2, column=1, padx=5)


# ELECTRICITY

tk.Label(
    input_frame,
    text="Electricity Used (kWh):",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=3, column=0, pady=6, sticky="w")


electricity_entry = tk.Entry(
    input_frame,
    width=20,
    font=("Arial", 9)
)

electricity_entry.grid(row=3, column=1, padx=5)


# LPG

tk.Label(
    input_frame,
    text="LPG Used (kg):",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=4, column=0, pady=6, sticky="w")


lpg_entry = tk.Entry(
    input_frame,
    width=20,
    font=("Arial", 9)
)

lpg_entry.grid(row=4, column=1, padx=5)


# WASTE

tk.Label(
    input_frame,
    text="Waste Generated (kg):",
    bg="#EAF5EC",
    font=("Arial", 9)
).grid(row=5, column=0, pady=6, sticky="w")


waste_entry = tk.Entry(
    input_frame,
    width=20,
    font=("Arial", 9)
)

waste_entry.grid(row=5, column=1, padx=5)


# =============================================
# BUTTONS
# =============================================

button_frame = tk.Frame(
    left_frame,
    bg="#EAF5EC"
)

button_frame.pack(pady=9)


tk.Button(
    button_frame,
    text="Calculate",
    command=calculate,
    bg="#36A269",
    fg="white",
    font=("Arial", 9, "bold"),
    width=11
).grid(row=0, column=0, padx=3)


tk.Button(
    button_frame,
    text="Save Record",
    command=save_data,
    bg="#176B3A",
    fg="white",
    font=("Arial", 9, "bold"),
    width=11
).grid(row=0, column=1, padx=3)


tk.Button(
    button_frame,
    text="History",
    command=show_history,
    bg="#407D65",
    fg="white",
    font=("Arial", 9, "bold"),
    width=11
).grid(row=0, column=2, padx=3)


# =============================================
# RESULTS SECTION
# =============================================

result_label = tk.Label(
    right_frame,
    text="Total Carbon Footprint: 0.00 kg CO2e",
    font=("Arial", 12, "bold"),
    bg="#EAF5EC",
    fg="#176B3A"
)

result_label.pack(pady=7)


breakdown_label = tk.Label(
    right_frame,
    text="Category-wise Emissions",
    font=("Arial", 9),
    bg="#EAF5EC",
    justify="left"
)

breakdown_label.pack(pady=3)


# =============================================
# GRAPH
# =============================================

graph = tk.Canvas(
    right_frame,
    width=380,
    height=165,
    bg="white",
    highlightthickness=1,
    highlightbackground="#A5C7AE"
)

graph.pack(pady=5)


# =============================================
# SUGGESTIONS
# =============================================

suggestion_label = tk.Label(
    right_frame,
    text="Sustainability Suggestions will appear here.",
    font=("Arial", 9),
    bg="#EAF5EC",
    fg="#176B3A",
    justify="left",
    wraplength=380
)

suggestion_label.pack(pady=5)


# =============================================
# COMPARISON
# =============================================

comparison_label = tk.Label(
    root,
    text="Save records to compare your emissions.",
    font=("Arial", 9, "bold"),
    bg="#EAF5EC",
    fg="#176B3A",
    wraplength=800
)

comparison_label.pack(pady=3)


# =============================================
# HISTORY TABLE
# =============================================

history_frame = tk.LabelFrame(
    root,
    text="Previous Carbon Footprint Records",
    bg="#EAF5EC",
    font=("Arial", 9, "bold"),
    padx=5,
    pady=3
)

history_frame.pack(
    fill="x",
    padx=15,
    pady=4
)


history_table = ttk.Treeview(
    history_frame,
    columns=("ID", "Name", "Date", "Total"),
    show="headings",
    height=3
)


history_table.heading("ID", text="ID")
history_table.heading("Name", text="Name")
history_table.heading("Date", text="Date")
history_table.heading("Total", text="Total CO2e (kg)")


history_table.column(
    "ID",
    width=50,
    anchor="center"
)

history_table.column(
    "Name",
    width=150,
    anchor="center"
)

history_table.column(
    "Date",
    width=150,
    anchor="center"
)

history_table.column(
    "Total",
    width=150,
    anchor="center"
)


history_table.pack(
    fill="x",
    padx=5,
    pady=3
)


# =============================================
# INITIALIZE DATABASE
# =============================================

calculated_data = None

try:

    create_table()

    show_history()

except mysql.connector.Error as e:

    messagebox.showerror(
        "Database Connection Error",
        str(e)
    )


# =============================================
# RUN APPLICATION
# =============================================

root.mainloop()