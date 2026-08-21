from datetime import date

#function for calculating BMI
def calculate_bmi(weight_kg, height_cm):
    if not weight_kg or not height_cm:
        return None

    height_cm=height_cm/100 #convert cm to m
    bmi = weight_kg / (height_cm ** 2)
    return round(bmi, 2)

#function for catogorizing the bmi
def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal weight
    elif 25 <= bmi <30:
        return "Overweight"
    else:
        return "Obese"

#function for calculating the age of a person
def calculate_age(birth_date):

    try:
        birth=date.fromisoformat(birth_date)
    except:
        return None

    today = date.today()
    age=today.year-birth.year 

    if (today.month,today.day) < (birth.month,birth.day):
        age -=1
    return age

#function for calculating the BMR

def calculate_bmr(weight_kg, height_cm, age):
    if sex.lower() == "male":
        bmr = (10*weight_kg)+(6.25*height_cm)-(5*age)+5
    else:
        bmr=(10*weight_kg)+(6.25*height_cm)-(5*age)-161

    return round(bmr, 2)

#function for calculating the TDEE

def calculate_tdee(bmr, activity_level):
    return round(bmr*activity_level, 2)