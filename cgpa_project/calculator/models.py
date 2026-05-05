from django.db import models


# =========================
# STUDENT MODEL
# =========================
class Student(models.Model):
    name = models.CharField(max_length=100)
    matric = models.CharField(max_length=50, unique=True)

    faculty = models.CharField(max_length=100, default="Not set")
    department = models.CharField(max_length=100, default="Not set")
    programme = models.CharField(max_length=100, default="Not set")
    level = models.CharField(max_length=20, default="100")

    def __str__(self):
        return f"{self.name} ({self.matric})"


# =========================
# STUDENT COURSE MODEL
# =========================
class StudentCourse(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    course_name = models.CharField(max_length=100)
    score = models.IntegerField(default=0)
    course_unit = models.PositiveIntegerField(default=0)

    # -------------------------
    # LETTER GRADE
    # -------------------------
    def grade(self):
        if self.score >= 70:
            return "A"
        elif self.score >= 60:
            return "B"
        elif self.score >= 50:
            return "C"
        elif self.score >= 45:
            return "D"
        elif self.score >= 40:
            return "E"
        else:
            return "F"

    # -------------------------
    # SCORE VALIDATION
    # -------------------------
    def clean(self):
        if self.score < 0:
            self.score = 0
        if self.score > 100:
            self.score = 100

    # -------------------------
    # GRADE POINT SYSTEM
    # -------------------------
    def grade_point(self):
        if self.score >= 70:
            return 5
        elif self.score >= 60:
            return 4
        elif self.score >= 50:
            return 3
        elif self.score >= 45:
            return 2
        elif self.score >= 40:
            return 1
        else:
            return 0

    # -------------------------
    # TOTAL QUALITY POINTS
    # -------------------------
    def total_points(self):
        return self.grade_point() * self.course_unit

    # -------------------------
    # DISPLAY FORMAT
    # -------------------------
    def __str__(self):
        return f"{self.course_name} - {self.student.name}"