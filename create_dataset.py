import csv
import random

first_names = [
    "John", "Joseph", "Adam", "Brian", "Melissa",
    "Lori", "David", "Sarah", "Michael", "Emma"
]

last_names = [
    "Jackson", "Edwards", "Morales", "Fry", "Jacobson",
    "Smith", "Johnson", "Brown", "Wilson", "Taylor"
]

headers = [
    "id",
    "first_name",
    "last_name",
    "email",
    "gender",
    "part_time_job",
    "absences",
    "extracurricular_activities",
    "weekly_self_study_hours",
    "career_aspiration",
    "math_score",
    "history_score",
    "physics_score",
    "chemistry_score",
    "biology_score",
    "english_score",
    "geography_score"
]

with open("student-scores.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=headers)
    writer.writeheader()

    for i in range(1, 2001):

        first = random.choice(first_names)
        last = random.choice(last_names)

        gender = random.choice(["male", "female"])

        writer.writerow({
            "id": i,
            "first_name": first,
            "last_name": last,
            "email": f"{first.lower()}.{last.lower()}.{i}@gmail.com",
            "gender": gender,
            "part_time_job": random.choice(["True", "False"]),
            "absences": random.randint(0, 20),
            "extracurricular_activities": random.choice(["True", "False"]),
            "weekly_self_study_hours": random.randint(1, 20),
            "career_aspiration": random.choice([
                "Engineer",
                "Doctor",
                "Teacher",
                "Designer",
                "Scientist",
                "Business"
            ]),
            "math_score": random.randint(40, 100),
            "history_score": random.randint(40, 100),
            "physics_score": random.randint(40, 100),
            "chemistry_score": random.randint(40, 100),
            "biology_score": random.randint(40, 100),
            "english_score": random.randint(40, 100),
            "geography_score": random.randint(40, 100)
        })

print("student-scores.csv created successfully!")
print("Total rows: 2000")


