def calculate_grade(score):
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    return "D"


students = [
    {"name": "An", "score": 85},
    {"name": "Binh", "score": 92},
    {"name": "Chi", "score": 74},
]

for student in students:
    student["grade"] = calculate_grade(student["score"])

high_scores = list(filter(lambda item: item["score"] >= 80, students))
names = [student["name"] for student in students]

print("Students:", students)
print("High scores:", high_scores)
print("Names:", names)

