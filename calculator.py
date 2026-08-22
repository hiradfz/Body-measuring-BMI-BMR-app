from datetime import date


def calculate_bmi(weight_kg, height_cm):
    try:
        weight_kg = float(weight_kg)
        height_cm = float(height_cm)

        if weight_kg <= 0 or height_cm <= 0:
            return None

        height_m = height_cm / 100
        bmi = weight_kg / (height_m * height_m)

        return round(bmi, 2)

    except:
        return None


def bmi_category(bmi):
    if bmi is None:
        return ""

    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def calculate_age(birth_date):
    try:
        birth = date.fromisoformat(birth_date)
    except:
        return None

    today = date.today()

    age = today.year - birth.year

    if (today.month, today.day) < (birth.month, birth.day):
        age -= 1

    return age


def calculate_bmr(sex, weight_kg, height_cm, age):
    try:
        sex = sex.strip().lower()
        weight_kg = float(weight_kg)
        height_cm = float(height_cm)
        age = int(age)

        if weight_kg <= 0 or height_cm <= 0 or age <= 0:
            return None

        if sex == "male":
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
        elif sex == "female":
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
        else:
            return None

        return round(bmr, 2)

    except:
        return None


def calculate_tdee(bmr, activity_level):
    try:
        if bmr is None:
            return None

        return round(float(bmr) * float(activity_level), 2)

    except:
        return None