import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database
import calculator


ACTIVITY_OPTIONS = [
    "1.2 Sedentary",
    "1.375 Light",
    "1.55 Moderate",
    "1.725 Active",
    "1.9 Very Active"
]

database.init_db()

window = tk.Tk()
window.title("Body Measurement Tracker")
window.geometry("1100x750")

notebook = ttk.Notebook(window)

profile_tab = ttk.Frame(notebook)
measure_tab = ttk.Frame(notebook)
history_tab = ttk.Frame(notebook)
chart_tab = ttk.Frame(notebook)

notebook.add(profile_tab, text="Profile / Calculator")
notebook.add(measure_tab, text="Save Measurement")
notebook.add(history_tab, text="History")
notebook.add(chart_tab, text="Chart")

notebook.pack(fill="both", expand=True)


# Helper functions

def get_float_or_none(value):
    value = value.strip()

    if value == "":
        return None

    return float(value)


def validate_date(date_text):
    datetime.strptime(date_text, "%Y-%m-%d")


def set_entry_value(entry, value):
    entry.delete(0, tk.END)

    if value is not None:
        entry.insert(0, str(value))


def create_scrollable_frame(parent):
    container = ttk.Frame(parent)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container, highlightthickness=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)

    inner_frame = ttk.Frame(canvas)

    inner_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=inner_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return inner_frame


def get_activity_level():
    text = profile_activity_combo.get().strip()

    if not text:
        return 1.2

    try:
        return float(text.split()[0])
    except:
        return 1.2

# Profile functions

def save_profile_and_calculate():
    try:
        name = profile_name_entry.get().strip()
        sex = profile_sex_combo.get().strip().lower()
        birth_date_text = profile_birth_entry.get().strip()
        height_cm = float(profile_height_entry.get())
        weight_kg = float(profile_weight_entry.get())
        activity_level = get_activity_level()

        if sex not in ["male", "female"]:
            messagebox.showerror("Error", "Sex must be male or female.")
            return

        validate_date(birth_date_text)

        database.save_profile(
            name,
            sex,
            birth_date_text,
            height_cm,
            weight_kg,
            activity_level
        )

        age = calculator.calculate_age(birth_date_text)

        if age is None:
            messagebox.showerror("Error", "Invalid birth date.")
            return

        bmi = calculator.calculate_bmi(weight_kg, height_cm)
        bmi_text = calculator.bmi_category(bmi)
        bmr = calculator.calculate_bmr(sex, weight_kg, height_cm, age)
        tdee = calculator.calculate_tdee(bmr, activity_level)

        result = f"""
                Name: {name}
                Sex: {sex}
                Birth date: {birth_date_text}
                Age: {age}

                Height: {height_cm} cm
                Weight: {weight_kg} kg

                BMI: {bmi}
                BMI category: {bmi_text}

                BMR: {bmr} calories/day
                TDEE: {tdee} calories/day
                """

        profile_result_label.config(text=result)

        messagebox.showinfo("Success", "Profile saved and calculated.")

    except ValueError as error:
        messagebox.showerror(
            "Error",
            "Please check profile fields.\n\n"
            "Date format must be YYYY-MM-DD.\n"
            "Height and weight must be numbers.\n\n"
            f"Details: {error}"
        )

    except Exception as error:
        messagebox.showerror("Database error", str(error))


def load_profile():
    profile = database.get_profile()

    if not profile:
        profile_activity_combo.set(ACTIVITY_OPTIONS[0])
        return

    profile_name_entry.insert(0, profile.get("name", ""))
    profile_sex_combo.set(profile.get("sex", ""))
    profile_birth_entry.insert(0, profile.get("birth_date", ""))

    if profile.get("height_cm") is not None:
        profile_height_entry.insert(0, str(profile.get("height_cm")))

    if profile.get("weight_kg") is not None:
        profile_weight_entry.insert(0, str(profile.get("weight_kg")))

    activity_level = profile.get("activity_level")

    if activity_level is None:
        profile_activity_combo.set(ACTIVITY_OPTIONS[0])
    else:
        selected_option = ACTIVITY_OPTIONS[0]

        for option in ACTIVITY_OPTIONS:
            option_value = float(option.split()[0])

            if abs(option_value - float(activity_level)) < 0.001:
                selected_option = option
                break

        profile_activity_combo.set(selected_option)

# Measurement functions

def clear_measurement_form():
    measurement_date_entry.delete(0, tk.END)
    measurement_date_entry.insert(0, date.today().isoformat())

    for entry in measurement_entries.values():
        entry.delete(0, tk.END)


def load_latest_measurement():
    latest = database.get_latest_measurement()

    if not latest:
        messagebox.showinfo("Info", "No saved measurement found.")
        return

    clear_measurement_form()

    measurement_date_entry.delete(0, tk.END)
    measurement_date_entry.insert(0, latest.get("date", date.today().isoformat()))

    for field in database.NUMERIC_MEASUREMENT_FIELDS:
        set_entry_value(measurement_entries[field], latest.get(field))


def save_measurement():
    try:
        measurement_date = measurement_date_entry.get().strip()

        validate_date(measurement_date)

        data = {
            "date": measurement_date
        }

        for field in database.NUMERIC_MEASUREMENT_FIELDS:
            data[field] = get_float_or_none(measurement_entries[field].get())

        database.save_measurement(data)

        messagebox.showinfo(
            "Success",
            f"Measurement for {measurement_date} saved."
        )

    except ValueError as error:
        messagebox.showerror(
            "Error",
            "Please check measurement fields.\n\n"
            "Date format must be YYYY-MM-DD.\n"
            "All measurement values must be numbers or empty.\n\n"
            f"Details: {error}"
        )

    except Exception as error:
        messagebox.showerror("Database error", str(error))

# History functions

def search_history():
    try:
        from_date = history_from_entry.get().strip()
        to_date = history_to_entry.get().strip()

        if from_date == "":
            from_date = "1900-01-01"
        else:
            validate_date(from_date)

        if to_date == "":
            to_date = "2999-12-31"
        else:
            validate_date(to_date)

        rows = database.search_measurements(from_date, to_date)

        for item in history_tree.get_children():
            history_tree.delete(item)

        for row in rows:
            values = []

            for field in database.MEASUREMENT_FIELDS:
                value = row.get(field)

                if value is None:
                    values.append("")
                else:
                    values.append(value)

            history_tree.insert("", "end", values=values)

    except ValueError as error:
        messagebox.showerror(
            "Error",
            "Please check history date filters.\n\n"
            "Date format must be YYYY-MM-DD.\n\n"
            f"Details: {error}"
        )

    except Exception as error:
        messagebox.showerror("Database error", str(error))


# Chart functions

def show_chart():
    try:
        metric = chart_metric_combo.get().strip()
        from_date = chart_from_entry.get().strip()
        to_date = chart_to_entry.get().strip()

        if metric not in database.NUMERIC_MEASUREMENT_FIELDS:
            messagebox.showerror("Error", "Please choose a valid metric.")
            return

        if from_date == "":
            from_date = "1900-01-01"
        else:
            validate_date(from_date)

        if to_date == "":
            to_date = "2999-12-31"
        else:
            validate_date(to_date)

        rows = database.get_chart_data(from_date, to_date, metric)

        chart_axis.clear()

        dates = []
        values = []

        for row in rows:
            if row["value"] is not None:
                dates.append(datetime.strptime(row["date"], "%Y-%m-%d"))
                values.append(row["value"])

        if len(values) == 0:
            chart_axis.set_title("No data found")
            chart_canvas.draw()
            return

        chart_axis.plot(dates, values, marker="o")

        chart_axis.set_title(f"{metric} over time")
        chart_axis.set_xlabel("Date")
        chart_axis.set_ylabel(metric)

        chart_figure.autofmt_xdate()
        chart_figure.tight_layout()

        chart_canvas.draw()

    except ValueError as error:
        messagebox.showerror(
            "Error",
            "Please check chart fields.\n\n"
            "Date format must be YYYY-MM-DD.\n\n"
            f"Details: {error}"
        )

    except Exception as error:
        messagebox.showerror("Chart error", str(error))


# Profile tab UI

profile_form = ttk.Frame(profile_tab)
profile_form.pack(anchor="nw", padx=10, pady=10)

ttk.Label(
    profile_form,
    text="Name:"
).grid(row=0, column=0, sticky="e", padx=8, pady=4)

profile_name_entry = ttk.Entry(profile_form, width=30)
profile_name_entry.grid(row=0, column=1, sticky="w", padx=8, pady=4)


ttk.Label(
    profile_form,
    text="Sex:"
).grid(row=1, column=0, sticky="e", padx=8, pady=4)

profile_sex_combo = ttk.Combobox(
    profile_form,
    width=27,
    values=["male", "female"],
    state="readonly"
)
profile_sex_combo.grid(row=1, column=1, sticky="w", padx=8, pady=4)


ttk.Label(
    profile_form,
    text="Birth date YYYY-MM-DD:"
).grid(row=2, column=0, sticky="e", padx=8, pady=4)

profile_birth_entry = ttk.Entry(profile_form, width=30)
profile_birth_entry.grid(row=2, column=1, sticky="w", padx=8, pady=4)


ttk.Label(
    profile_form,
    text="Height cm:"
).grid(row=3, column=0, sticky="e", padx=8, pady=4)

profile_height_entry = ttk.Entry(profile_form, width=30)
profile_height_entry.grid(row=3, column=1, sticky="w", padx=8, pady=4)


ttk.Label(
    profile_form,
    text="Weight kg:"
).grid(row=4, column=0, sticky="e", padx=8, pady=4)

profile_weight_entry = ttk.Entry(profile_form, width=30)
profile_weight_entry.grid(row=4, column=1, sticky="w", padx=8, pady=4)


ttk.Label(
    profile_form,
    text="Activity level:"
).grid(row=5, column=0, sticky="e", padx=8, pady=4)

profile_activity_combo = ttk.Combobox(
    profile_form,
    width=27,
    values=ACTIVITY_OPTIONS,
    state="readonly"
)
profile_activity_combo.grid(row=5, column=1, sticky="w", padx=8, pady=4)


ttk.Button(
    profile_tab,
    text="Save Profile and Calculate",
    command=save_profile_and_calculate
).pack(anchor="nw", padx=10, pady=5)

profile_result_label = ttk.Label(
    profile_tab,
    text="",
    justify="left"
)
profile_result_label.pack(anchor="nw", padx=10, pady=10)

# Measurement tab UI

measurement_button_frame = ttk.Frame(measure_tab)
measurement_button_frame.pack(side="bottom", fill="x", pady=8)

ttk.Button(
    measurement_button_frame,
    text="Save Measurement",
    command=save_measurement
).pack(pady=5)


measurement_top = ttk.Frame(measure_tab)
measurement_top.pack(side="top", fill="x", padx=10, pady=8)

ttk.Label(
    measurement_top,
    text="Date YYYY-MM-DD:"
).pack(side="left")

measurement_date_entry = ttk.Entry(measurement_top, width=15)
measurement_date_entry.pack(side="left", padx=5)
measurement_date_entry.insert(0, date.today().isoformat())

ttk.Button(
    measurement_top,
    text="Clear",
    command=clear_measurement_form
).pack(side="right", padx=5)

ttk.Button(
    measurement_top,
    text="Load Latest",
    command=load_latest_measurement
).pack(side="right", padx=5)


measurement_inner = create_scrollable_frame(measure_tab)

measurement_entries = {}

for index, field in enumerate(database.NUMERIC_MEASUREMENT_FIELDS):
    ttk.Label(
        measurement_inner,
        text=field
    ).grid(row=index, column=0, sticky="e", padx=8, pady=2)

    entry = ttk.Entry(measurement_inner, width=20)
    entry.grid(row=index, column=1, sticky="w", padx=8, pady=2)

    measurement_entries[field] = entry


# History tab UI

history_top = ttk.Frame(history_tab)
history_top.pack(fill="x", padx=10, pady=8)

ttk.Label(
    history_top,
    text="From YYYY-MM-DD:"
).pack(side="left")

history_from_entry = ttk.Entry(history_top, width=13)
history_from_entry.pack(side="left", padx=5)

ttk.Label(
    history_top,
    text="To YYYY-MM-DD:"
).pack(side="left", padx=(15, 0))

history_to_entry = ttk.Entry(history_top, width=13)
history_to_entry.pack(side="left", padx=5)

ttk.Button(
    history_top,
    text="Search",
    command=search_history
).pack(side="left", padx=10)


history_table_frame = ttk.Frame(history_tab)
history_table_frame.pack(fill="both", expand=True, padx=10, pady=8)

history_tree = ttk.Treeview(
    history_table_frame,
    columns=database.MEASUREMENT_FIELDS,
    show="headings"
)

history_vertical_scrollbar = ttk.Scrollbar(
    history_table_frame,
    orient="vertical",
    command=history_tree.yview
)

history_horizontal_scrollbar = ttk.Scrollbar(
    history_table_frame,
    orient="horizontal",
    command=history_tree.xview
)

history_tree.configure(
    yscrollcommand=history_vertical_scrollbar.set,
    xscrollcommand=history_horizontal_scrollbar.set
)

history_tree.grid(row=0, column=0, sticky="nsew")
history_vertical_scrollbar.grid(row=0, column=1, sticky="ns")
history_horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

history_table_frame.grid_rowconfigure(0, weight=1)
history_table_frame.grid_columnconfigure(0, weight=1)

for field in database.MEASUREMENT_FIELDS:
    history_tree.heading(field, text=field)
    history_tree.column(field, width=95, anchor="center")


# Chart tab UI


chart_top = ttk.Frame(chart_tab)
chart_top.pack(fill="x", padx=10, pady=8)

ttk.Label(
    chart_top,
    text="Metric:"
).pack(side="left")

chart_metric_combo = ttk.Combobox(
    chart_top,
    width=20,
    values=database.NUMERIC_MEASUREMENT_FIELDS,
    state="readonly"
)
chart_metric_combo.pack(side="left", padx=5)
chart_metric_combo.set("weight_kg")

ttk.Label(
    chart_top,
    text="From YYYY-MM-DD:"
).pack(side="left", padx=(15, 0))

chart_from_entry = ttk.Entry(chart_top, width=13)
chart_from_entry.pack(side="left", padx=5)

ttk.Label(
    chart_top,
    text="To YYYY-MM-DD:"
).pack(side="left", padx=(15, 0))

chart_to_entry = ttk.Entry(chart_top, width=13)
chart_to_entry.pack(side="left", padx=5)

ttk.Button(
    chart_top,
    text="Show Chart",
    command=show_chart
).pack(side="left", padx=10)


chart_figure = Figure(figsize=(8, 4), dpi=100)
chart_axis = chart_figure.add_subplot(111)

chart_axis.set_title("Choose a metric and click Show Chart")
chart_axis.set_xlabel("Date")
chart_axis.set_ylabel("Value")

chart_canvas = FigureCanvasTkAgg(chart_figure, master=chart_tab)
chart_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=8)


# ----------------------------
# Start app
# ----------------------------

load_profile()
window.mainloop()