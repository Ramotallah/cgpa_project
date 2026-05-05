from django.http import HttpResponse
from reportlab.pdfgen import canvas
from django.shortcuts import render, redirect
from .forms import LoginForm, GPAForm
from .models import StudentCourse


# LOGIN VIEW
def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            request.session['name'] = form.cleaned_data['name']
            request.session['matric'] = form.cleaned_data['matric']
            request.session['department'] = form.cleaned_data['department']
            request.session['programme'] = form.cleaned_data['programme']
            request.session['faculty'] = form.cleaned_data['faculty']
            request.session['level'] = form.cleaned_data['level']

            return redirect('gpa')

    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})



# DASHBOARD VIEW
def dashboard_view(request):
    if 'name' not in request.session:
        return redirect('login')

    return render(request, 'dashboard.html', {
        'name': request.session.get('name'),
        'matric': request.session.get('matric'),
        'department': request.session.get('department'),
        'programme': request.session.get('programme'),
        'faculty': request.session.get('faculty'),
        'level': request.session.get('level'),
    })


# GPA VIEW 
def gpa_view(request):
    if 'name' not in request.session:
        return redirect('login')

    name = request.session['name']

    if request.method == "POST":
        form = GPAForm(request.POST)

        if form.is_valid():
            course = form.cleaned_data['course_name']
            score = form.cleaned_data['score']
            unit = form.cleaned_data['course_unit']

            # SCORE TO GRADE POINT
            if score >= 70:
                gp = 5
            elif score >= 60:
                gp = 4
            elif score >= 50:
                gp = 3
            elif score >= 45:
                gp = 2
            elif score >= 40:
                gp = 1
            else:
                gp = 0

            StudentCourse.objects.create(
                username=name,
                course_name=course,
                score=score,
                course_unit=unit,
                grade_point=gp * unit
            )

            return redirect('gpa')

    else:
        form = GPAForm()

    courses = StudentCourse.objects.filter(username=name)

    total_points = sum(c.grade_point for c in courses)
    total_units = sum(c.course_unit for c in courses)

    gpa = round(total_points / total_units, 2) if total_units > 0 else 0

    return render(request, 'gpa.html', {
        'form': form,
        'courses': courses,
        'gpa': gpa,

        'name': request.session.get('name'),
        'matric': request.session.get('matric'),
        'department': request.session.get('department'),
        'programme': request.session.get('programme'),
        'faculty': request.session.get('faculty'),
        'level': request.session.get('level'),
    })


# DELETE COURSE
def delete_course(request, id):
    if 'name' not in request.session:
        return redirect('login')

    name = request.session['name']
    StudentCourse.objects.get(id=id, username=name).delete()

    return redirect('gpa')


# EDIT COURSE

def edit_course(request, id):
    if 'name' not in request.session:
        return redirect('login')

    name = request.session['name']
    course = StudentCourse.objects.get(id=id, username=name)

    if request.method == "POST":
        form = GPAForm(request.POST)

        if form.is_valid():
            course.course_name = form.cleaned_data['course_name']
            course.score = form.cleaned_data['score']
            course.course_unit = form.cleaned_data['course_unit']

            # SCORE TO GRADE POINT
            if course.score >= 70:
                gp = 5
            elif course.score >= 60:
                gp = 4
            elif course.score >= 50:
                gp = 3
            elif course.score >= 45:
                gp = 2
            elif course.score >= 40:
                gp = 1
            else:
                gp = 0

            course.grade_point = gp * course.course_unit
            course.save()

            return redirect('gpa')

    else:
        form = GPAForm(initial={
            'course_name': course.course_name,
            'score': course.score,
            'course_unit': course.course_unit
        })

    return render(request, 'gpa.html', {
        'form': form,
        'courses': StudentCourse.objects.filter(username=name),
        'gpa': 0
    })


# DOWNLOAD PDF REPORT
def download_pdf(request):
    if 'name' not in request.session:
        return redirect('login')

    name = request.session['name']
    courses = StudentCourse.objects.filter(username=name)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="gpa_report.pdf"'

    p = canvas.Canvas(response)

    y = 800

    # TITLE
    p.setFont("Helvetica-Bold", 16)
    p.drawString(180, y, "GPA RESULT REPORT")
    y -= 40

    # STUDENT INFO
    p.setFont("Helvetica", 11)
    p.drawString(50, y, f"Name: {name}")
    y -= 20
    p.drawString(50, y, f"Matric: {request.session.get('matric')}")
    y -= 20
    p.drawString(50, y, f"Department: {request.session.get('department')}")
    y -= 20
    p.drawString(50, y, f"Programme: {request.session.get('programme')}")
    y -= 20
    p.drawString(50, y, f"Faculty: {request.session.get('faculty')}")
    y -= 20
    p.drawString(50, y, f"Level: {request.session.get('level')}")

    y -= 40

    # TABLE HEADER
    p.setFont("Helvetica-Bold", 10)
    p.drawString(30, y, "Course")
    p.drawString(160, y, "Score")
    p.drawString(220, y, "Grade")
    p.drawString(290, y, "Unit")
    p.drawString(350, y, "GP")

    y -= 20

    total_points = 0
    total_units = 0

    p.setFont("Helvetica", 10)

    for c in courses:

        # SCORE TO GRADE
        if c.score >= 70:
            grade = "A"
        elif c.score >= 60:
            grade = "B"
        elif c.score >= 50:
            grade = "C"
        elif c.score >= 45:
            grade = "D"
        elif c.score >= 40:
            grade = "E"
        else:
            grade = "F"

        total_points += c.grade_point
        total_units += c.course_unit

        if y < 100:
            p.showPage()
            y = 800

        p.drawString(30, y, c.course_name)
        p.drawString(160, y, str(c.score))
        p.drawString(220, y, grade)
        p.drawString(290, y, str(c.course_unit))
        p.drawString(350, y, str(c.grade_point))

        y -= 20

    gpa = round(total_points / total_units, 2) if total_units > 0 else 0

    y -= 30
    p.setFont("Helvetica-Bold", 12)
    p.drawString(30, y, f"GPA: {gpa}")

    if gpa >= 4.5:
        result = "First Class"
    elif gpa >= 3.5:
        result = "Second Class Upper"
    elif gpa >= 2.5:
        result = "Second Class Lower"
    else:
        result = "Pass"

    y -= 20
    p.drawString(30, y, f"Class: {result}")

    p.showPage()
    p.save()

    return response


# LOGOUT VIEW
def logout_view(request):
    request.session.flush()
    return redirect('login')
