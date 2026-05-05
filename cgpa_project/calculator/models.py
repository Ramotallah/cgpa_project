from django.db import models

class StudentCourse(models.Model):
    username = models.CharField(max_length=100)
    course_name = models.CharField(max_length=100)
    score = models.IntegerField(default=0)
    course_unit = models.IntegerField()
    grade_point = models.IntegerField()
def __str__(self):
        return self.course_name