class Person:
    def __init__(self, name):
        self.name = name

    def introduce(self):
        return f"My name is {self.name}"


class Student(Person):
    def __init__(self, name, score):
        super().__init__(name)
        self.score = score

    def passed(self, passing_score=80):
        return self.score >= passing_score


def parse_score(value):
    try:
        return int(value)
    except ValueError as error:
        raise ValueError(f"Invalid score: {value}") from error


student = Student("An", parse_score("85"))

print(student.introduce())
print("Passed:", student.passed())

