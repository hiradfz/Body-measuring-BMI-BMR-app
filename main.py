import tkinter as tk
from tkinter import messagebox
from datetime import date, datetime

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkcalendar import Calendar

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database
import calculator


# Theme colors

ACTIVITY_OPTIONS = [
    "1.2 Sedentary",
    "1.375 Light",
    "1.55 Moderate",
    "1.725 Active",
    "1.9 Very Active"
]

BG = "#0f1116"
CARD_BG = "#151a23"
FIELD_BG = "#0d1117"
TEXT_COLOR = "#e8ecf3"
MUTED_TEXT = "#aab2c5"
ACCENT = "#0d6efd"
BORDER = "#2b3242"


database.init_db()


# Theme setup

style = ttk.Style(theme="darkly")
window = style.master

window.title("Body Measurement Tracker")
window.geometry("1150x780")
window.minsize(1000, 700)
window.configure(background=BG)


# Custom styles

style.configure("TLabel", font=("Segoe UI", 10))
style.configure("TButton", font=("Segoe UI", 10))
style.configure("TEntry", font=("Segoe UI", 10))
style.configure("TCombobox", font=("Segoe UI", 10))
style.configure("TNotebook.Tab", font=("Segoe UI", 10), padding=[14, 7])
style.configure("TNotebook", background=BG, borderwidth=0)

style.configure("Card.TFrame", background=CARD_BG)
style.configure("Card.TLabel", background=CARD_BG, foreground=TEXT_COLOR)
style.configure(
    "Title.TLabel",
    background=CARD_BG,
    foreground="white",
    font=("Segoe UI", 16, "bold")
)

style.configure(
    "Card.TEntry",
    fieldbackground=FIELD_BG,
    foreground=TEXT_COLOR,
    insertcolor=TEXT_COLOR
)

style.configure(
    "Card.TCombobox",
    fieldbackground=FIELD_BG,
    foreground=TEXT_COLOR
)

style.configure(
    "Treeview",
    background=FIELD_BG,
    fieldbackground=FIELD_BG,
    foreground=TEXT_COLOR,
    rowheight=26,
    borderwidth=0,
    font=("Segoe UI", 9)
)

style.configure(
    "Treeview.Heading",
    background="#1b2130",
    foreground="white",
    font=("Segoe UI", 9, "bold")
)

style.map(
    "Treeview",
    background=[("selected", ACCENT)],
    foreground=[("selected", "white")]
)

# Notebook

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


def get_activity_level():
    text = profile_activity_combo.get().strip()

    if not text:
        return 1.2

    try:
        return float(text.split()[0])
    except:
        return 1.2


def create_scrollable_frame(parent):
    container = ttk.Frame(parent, style="Card.TFrame")
    container.pack(fill="both", expand=True, padx=15, pady=(5, 5))

    canvas = tk.Canvas(
        container,
        bg=CARD_BG,
        highlightthickness=0
    )

    scrollbar = ttk.Scrollbar(
        container,
        orient="vertical",
        command=canvas.yview
    )

    inner_frame = ttk.Frame(canvas, style="Card.TFrame")

    inner_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    window_id = canvas.create_window(
        (0, 0),
        window=inner_frame,
        anchor="nw"
    )

    canvas.bind(
        "<Configure>",
        lambda e: canvas.itemconfigure(window_id, width=e.width)
    )

    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return inner_frame


def apply_chart_style():
    chart_axis.set_facecolor(CARD_BG)

    chart_axis.tick_params(colors=TEXT_COLOR)

    chart_axis.xaxis.label.set_color(TEXT_COLOR)
    chart_axis.yaxis.label.set_color(TEXT_COLOR)
    chart_axis.title.set_color("white")

    for spine in chart_axis.spines.values():
        spine.set_color(BORDER)

    chart_axis.grid(
        color=BORDER,
        linestyle="--",
        linewidth=0.6
    )


# Calendar popup

def open_birth_date_calendar():
    popup = tk.Toplevel(window)
    popup.title("Select Birth Date")
    popup.geometry("380x360")
    popup.configure(bg=CARD_BG)
    popup.resizable(False, False)
    popup.transient(window)
    popup.grab_set()

    title_label = tk.Label(
        popup,
        text="Select Birth Date",
        bg=CARD_BG,
        fg="white",
        font=("Segoe UI", 13, "bold")
    )
    title_label.pack(pady=(18, 8))

    current_date_text = profile_birth_entry.get().strip()

    calendar_kwargs = {
        "master": popup,
        "selectmode": "day",
        "date_pattern": "yyyy-mm-dd",
        "background": CARD_BG,
        "foreground": TEXT_COLOR,
        "selectbackground": ACCENT,
        "selectforeground": "white",
        "normalbackground": CARD_BG,
        "normalforeground": TEXT_COLOR,
        "weekendbackground": "#1b2130",
        "weekendforeground": MUTED_TEXT,
        "headersbackground": "#1b2130",
        "headersforeground": TEXT_COLOR,
        "bordercolor": CARD_BG
    }

    try:
        selected_datetime = datetime.strptime(current_date_text, "%Y-%m-%d")
        calendar_kwargs["year"] = selected_datetime.year
        calendar_kwargs["month"] = selected_datetime.month
        calendar_kwargs["day"] = selected_datetime.day
    except:
        pass

    try:
        calendar = Calendar(**calendar_kwargs)
    except Exception:
        calendar = Calendar(
            popup,
            selectmode="day",
            date_pattern="yyyy-mm-dd"
        )

    calendar.pack(padx=20, pady=10)

    def choose_date():
        selected_date = calendar.get_date()
        profile_birth_entry.delete(0, tk.END)
        profile_birth_entry.insert(0, selected_date)
        popup.destroy()

    button_frame = tk.Frame(popup, bg=CARD_BG)
    button_frame.pack(pady=12)

    ttk.Button(
        button_frame,
        text="Select",
        command=choose_date,
        bootstyle="primary"
    ).pack(side="left", padx=6)

    ttk.Button(
        button_frame,
        text="Cancel",
        command=popup.destroy,
        bootstyle="secondary"
    ).pack(side="left", padx=6)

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

    profile_name_entry.insert(0, profile.get("name") or "")

    sex_value = (profile.get("sex") or "").lower()
    profile_sex_combo.set(sex_value)

    profile_birth_entry.insert(0, profile.get("birth_date") or "")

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
        apply_chart_style()

        dates = []
        values = []

        for row in rows:
            if row["value"] is not None:
                dates.append(datetime.strptime(row["date"], "%Y-%m-%d"))
                values.append(row["value"])

        if len(values) == 0:
            chart_axis.set_title("No data found", color="white")
            chart_canvas.draw()
            return

        chart_axis.plot(
            dates,
            values,
            marker="o",
            color=ACCENT,
            linewidth=2
        )

        chart_axis.set_title(f"{metric} over time", color="white")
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

profile_card = ttk.Frame(
    profile_tab,
    style="Card.TFrame",
    padding=20
)
profile_card.pack(fill="both", expand=True, padx=15, pady=15)

ttk.Label(
    profile_card,
    text="Profile / Calculator",
    style="Title.TLabel"
).pack(anchor="w", pady=(0, 15))

profile_form = ttk.Frame(profile_card, style="Card.TFrame")
profile_form.pack(anchor="w")


# Name
ttk.Label(
    profile_form,
    text="Name:",
    style="Card.TLabel"
).grid(row=0, column=0, sticky="e", padx=(0, 12), pady=6)

profile_name_entry = ttk.Entry(
    profile_form,
    width=32,
    style="Card.TEntry"
)
profile_name_entry.grid(row=0, column=1, sticky="w", pady=6)


# Sex
ttk.Label(
    profile_form,
    text="Sex:",
    style="Card.TLabel"
).grid(row=1, column=0, sticky="e", padx=(0, 12), pady=6)

profile_sex_combo = ttk.Combobox(
    profile_form,
    width=29,
    values=["male", "female"],
    state="readonly",
    style="Card.TCombobox"
)
profile_sex_combo.grid(row=1, column=1, sticky="w", pady=6)


# Birth date
ttk.Label(
    profile_form,
    text="Birth date:",
    style="Card.TLabel"
).grid(row=2, column=0, sticky="e", padx=(0, 12), pady=6)

profile_birth_frame = ttk.Frame(profile_form, style="Card.TFrame")
profile_birth_frame.grid(row=2, column=1, sticky="w", pady=6)

profile_birth_entry = ttk.Entry(
    profile_birth_frame,
    width=16,
    style="Card.TEntry"
)
profile_birth_entry.pack(side="left")

ttk.Button(
    profile_birth_frame,
    text="📅 Calendar",
    command=open_birth_date_calendar,
    bootstyle="info"
).pack(side="left", padx=(10, 0))


# Height
ttk.Label(
    profile_form,
    text="Height cm:",
    style="Card.TLabel"
).grid(row=3, column=0, sticky="e", padx=(0, 12), pady=6)

profile_height_entry = ttk.Entry(
    profile_form,
    width=32,
    style="Card.TEntry"
)
profile_height_entry.grid(row=3, column=1, sticky="w", pady=6)


# Weight
ttk.Label(
    profile_form,
    text="Weight kg:",
    style="Card.TLabel"
).grid(row=4, column=0, sticky="e", padx=(0, 12), pady=6)

profile_weight_entry = ttk.Entry(
    profile_form,
    width=32,
    style="Card.TEntry"
)
profile_weight_entry.grid(row=4, column=1, sticky="w", pady=6)


# Activity level
ttk.Label(
    profile_form,
    text="Activity level:",
    style="Card.TLabel"
).grid(row=5, column=0, sticky="e", padx=(0, 12), pady=6)

profile_activity_combo = ttk.Combobox(
    profile_form,
    width=29,
    values=ACTIVITY_OPTIONS,
    state="readonly",
    style="Card.TCombobox"
)
profile_activity_combo.grid(row=5, column=1, sticky="w", pady=6)


ttk.Button(
    profile_card,
    text="Save Profile and Calculate",
    command=save_profile_and_calculate,
    bootstyle="primary"
).pack(anchor="w", pady=(18, 10))

profile_result_label = ttk.Label(
    profile_card,
    text="",
    style="Card.TLabel",
    justify="left",
    wraplength=750
)
profile_result_label.pack(anchor="w", pady=(5, 0))


# Measurement tab UI

measurement_bottom_card = ttk.Frame(
    measure_tab,
    style="Card.TFrame",
    padding=10
)
measurement_bottom_card.pack(
    side="bottom",
    fill="x",
    padx=15,
    pady=(5, 15)
)

ttk.Button(
    measurement_bottom_card,
    text="Save Measurement",
    command=save_measurement,
    bootstyle="primary"
).pack()


measurement_top_card = ttk.Frame(
    measure_tab,
    style="Card.TFrame",
    padding=12
)
measurement_top_card.pack(
    side="top",
    fill="x",
    padx=15,
    pady=(15, 5)
)

ttk.Label(
    measurement_top_card,
    text="Date YYYY-MM-DD:",
    style="Card.TLabel"
).pack(side="left")

measurement_date_entry = ttk.Entry(
    measurement_top_card,
    width=15,
    style="Card.TEntry"
)
measurement_date_entry.pack(side="left", padx=8)
measurement_date_entry.insert(0, date.today().isoformat())

ttk.Button(
    measurement_top_card,
    text="Clear",
    command=clear_measurement_form,
    bootstyle="secondary"
).pack(side="right", padx=5)

ttk.Button(
    measurement_top_card,
    text="Load Latest",
    command=load_latest_measurement,
    bootstyle="info"
).pack(side="right", padx=5)


measurement_inner = create_scrollable_frame(measure_tab)

measurement_entries = {}

for index, field in enumerate(database.NUMERIC_MEASUREMENT_FIELDS):
    ttk.Label(
        measurement_inner,
        text=field,
        style="Card.TLabel"
    ).grid(
        row=index,
        column=0,
        sticky="e",
        padx=10,
        pady=3
    )

    entry = ttk.Entry(
        measurement_inner,
        width=22,
        style="Card.TEntry"
    )
    entry.grid(
        row=index,
        column=1,
        sticky="w",
        padx=10,
        pady=3
    )

    measurement_entries[field] = entry


# History tab UI

history_top_card = ttk.Frame(
    history_tab,
    style="Card.TFrame",
    padding=12
)
history_top_card.pack(
    fill="x",
    padx=15,
    pady=(15, 5)
)

ttk.Label(
    history_top_card,
    text="From YYYY-MM-DD:",
    style="Card.TLabel"
).pack(side="left")

history_from_entry = ttk.Entry(
    history_top_card,
    width=13,
    style="Card.TEntry"
)
history_from_entry.pack(side="left", padx=8)

ttk.Label(
    history_top_card,
    text="To YYYY-MM-DD:",
    style="Card.TLabel"
).pack(side="left", padx=(15, 0))

history_to_entry = ttk.Entry(
    history_top_card,
    width=13,
    style="Card.TEntry"
)
history_to_entry.pack(side="left", padx=8)

ttk.Button(
    history_top_card,
    text="Search",
    command=search_history,
    bootstyle="primary"
).pack(side="left", padx=12)


history_table_card = ttk.Frame(
    history_tab,
    style="Card.TFrame",
    padding=10
)
history_table_card.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(5, 15)
)

history_tree = ttk.Treeview(
    history_table_card,
    columns=database.MEASUREMENT_FIELDS,
    show="headings"
)

history_vertical_scrollbar = ttk.Scrollbar(
    history_table_card,
    orient="vertical",
    command=history_tree.yview
)

history_horizontal_scrollbar = ttk.Scrollbar(
    history_table_card,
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

history_table_card.grid_rowconfigure(0, weight=1)
history_table_card.grid_columnconfigure(0, weight=1)

for field in database.MEASUREMENT_FIELDS:
    history_tree.heading(field, text=field)
    history_tree.column(field, width=95, anchor="center")


# Chart tab UI

chart_top_card = ttk.Frame(
    chart_tab,
    style="Card.TFrame",
    padding=12
)
chart_top_card.pack(
    fill="x",
    padx=15,
    pady=(15, 5)
)

ttk.Label(
    chart_top_card,
    text="Metric:",
    style="Card.TLabel"
).pack(side="left")

chart_metric_combo = ttk.Combobox(
    chart_top_card,
    width=20,
    values=database.NUMERIC_MEASUREMENT_FIELDS,
    state="readonly",
    style="Card.TCombobox"
)
chart_metric_combo.pack(side="left", padx=8)
chart_metric_combo.set("weight_kg")

ttk.Label(
    chart_top_card,
    text="From YYYY-MM-DD:",
    style="Card.TLabel"
).pack(side="left", padx=(15, 0))

chart_from_entry = ttk.Entry(
    chart_top_card,
    width=13,
    style="Card.TEntry"
)
chart_from_entry.pack(side="left", padx=8)

ttk.Label(
    chart_top_card,
    text="To YYYY-MM-DD:",
    style="Card.TLabel"
).pack(side="left", padx=(15, 0))

chart_to_entry = ttk.Entry(
    chart_top_card,
    width=13,
    style="Card.TEntry"
)
chart_to_entry.pack(side="left", padx=8)

ttk.Button(
    chart_top_card,
    text="Show Chart",
    command=show_chart,
    bootstyle="primary"
).pack(side="left", padx=12)


chart_card = ttk.Frame(
    chart_tab,
    style="Card.TFrame",
    padding=10
)
chart_card.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(5, 15)
)

chart_figure = Figure(
    figsize=(8, 4),
    dpi=100,
    facecolor=CARD_BG
)

chart_axis = chart_figure.add_subplot(111)

apply_chart_style()

chart_axis.set_title("Choose a metric and click Show Chart", color="white")

chart_canvas = FigureCanvasTkAgg(
    chart_figure,
    master=chart_card
)

chart_canvas.get_tk_widget().configure(bg=CARD_BG)
chart_canvas.get_tk_widget().pack(fill="both", expand=True)


# Start app


load_profile()
window.mainloop()