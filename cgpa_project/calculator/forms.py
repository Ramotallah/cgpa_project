from django import forms

class LoginForm(forms.Form):
    name = forms.CharField()
    matric = forms.CharField()
    department = forms.CharField()
    programme = forms.CharField()
    faculty = forms.CharField()
    level = forms.CharField()


class GPAForm(forms.Form):
    course_name = forms.CharField(max_length=100)
    score= forms.IntegerField(min_value=0, max_value=100)
    course_unit = forms.IntegerField(min_value=0, max_value=5)