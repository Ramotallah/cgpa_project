from django import forms


class GPAForm(forms.Form):
    course_name = forms.CharField(max_length=100)
    score = forms.IntegerField(min_value=0, max_value=100)
    course_unit = forms.IntegerField(min_value=1, max_value=5)