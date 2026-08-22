import sqlite3

DB_NAME = "body_tracker.db"

PROFILE_FIELDS = [
    "name",
    "sex",
    "birth_date",
    "height_cm",
    "weight_kg",
    "activity_level"
]

MEASUREMENT_FIELDS = [
    "date",
    "height_cm",
    "weight_kg",
    "shoulder_cm",
    "chest_cm",
    "belly_cm",
    "bicepr_cm",
    "bicepl_cm",
    "forearmr_cm",
    "forearml_cm",
    "hip_cm",
    "quadsr_cm",
    "quadsl_cm",
    "gluteusr_cm",
    "glutesl_cm",
    "calfr_cm",
    "calfl_cm",
    "calbelly_cm",
    "calwaist_cm",
    "calchest_cm",
    "calbicepr_cm",
    "calbicepl_cm",
    "calforearmr_cm",
    "calforearml_cm",
    "calquadsl_cm",
    "calquadsr_cm",
    "calgluteusr_cm",
    "calglutesl_cm"
]

NUMERIC_MEASUREMENT_FIELDS = [
    field for field in MEASUREMENT_FIELDS if field != "date"
]


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS profile (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        name TEXT,
        sex TEXT,
        birth_date TEXT,
        height_cm REAL,
        weight_kg REAL,
        activity_level REAL
    )
    """)

    measurement_columns_sql = ",\n".join(
        [f"{field} REAL" for field in NUMERIC_MEASUREMENT_FIELDS]
    )

    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS measurements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT UNIQUE,
        {measurement_columns_sql}
    )
    """)

    conn.commit()
    conn.close()


def save_profile(name, sex, birth_date, height_cm, weight_kg, activity_level):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO profile (
        id,
        name,
        sex,
        birth_date,
        height_cm,
        weight_kg,
        activity_level
    )
    VALUES (1, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        sex,
        birth_date,
        height_cm,
        weight_kg,
        activity_level
    ))

    conn.commit()
    conn.close()


def get_profile():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        name,
        sex,
        birth_date,
        height_cm,
        weight_kg,
        activity_level
    FROM profile
    WHERE id = 1
    """)

    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)

    return None


def save_measurement(data):
    if not data.get("date"):
        raise ValueError("Date is required.")

    columns = ["date"] + NUMERIC_MEASUREMENT_FIELDS

    values = [data.get("date")]

    for field in NUMERIC_MEASUREMENT_FIELDS:
        values.append(data.get(field))

    placeholders = ", ".join(["?"] * len(columns))

    sql = f"""
    INSERT OR REPLACE INTO measurements (
        {", ".join(columns)}
    )
    VALUES ({placeholders})
    """

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(sql, values)

    conn.commit()
    conn.close()


def search_measurements(from_date, to_date):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"""
    SELECT {", ".join(MEASUREMENT_FIELDS)}
    FROM measurements
    WHERE date BETWEEN ? AND ?
    ORDER BY date DESC
    """, (from_date, to_date))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_chart_data(from_date, to_date, column):
    if column not in NUMERIC_MEASUREMENT_FIELDS:
        return []

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"""
    SELECT date, {column} AS value
    FROM measurements
    WHERE date BETWEEN ? AND ?
    ORDER BY date ASC
    """, (from_date, to_date))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_latest_measurement():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"""
    SELECT {", ".join(MEASUREMENT_FIELDS)}
    FROM measurements
    ORDER BY date DESC
    LIMIT 1
    """)

    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)

    return None