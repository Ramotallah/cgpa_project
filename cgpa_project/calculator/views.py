from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from reportlab.pdfgen import canvas

from .models import Student, StudentCourse
from .forms import GPAForm


# =========================
# HELPER FUNCTION
# =========================
def calculate_gpa(courses):
    total_points = sum(c.total_points() for c in courses)
    total_units = sum(c.course_unit for c in courses)

    return round(total_points / total_units, 2) if total_units > 0 else 0


# SIGNUP
def signup_view(request):
    if request.method == "POST":
        name = request.POST.get('name').strip()
        matric = request.POST.get('matric').strip()

        if Student.objects.filter(matric=matric).exists():
            return render(request, 'signup.html', {
                'error': 'Matric already exists'
            })

        Student.objects.create(
            name=name,
            matric=matric,
            faculty=request.POST.get('faculty'),
            department=request.POST.get('department'),
            programme=request.POST.get('programme'),
            level=request.POST.get('level')
        )

        return redirect('login')

    return render(request, 'signup.html')
# LOGIN
def login_view(request):
    if request.method == "POST":
        name = request.POST.get('name').strip()
        matric = request.POST.get('matric').strip()

        try:
            student = Student.objects.get(
                name__iexact=name,
                matric=matric
            )
            request.session['student_id'] = student.id
            return redirect('gpa')

        except Student.DoesNotExist:
            return render(request, 'login.html', {
                'error': 'Invalid login details'
            })

    return render(request, 'login.html')
# GPA DASHBOARD
# =========================
def gpa_view(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    student = get_object_or_404(Student, id=student_id)
    courses = StudentCourse.objects.filter(student=student)

    form = GPAForm()

    if request.method == "POST":
        form = GPAForm(request.POST)
        if form.is_valid():
            StudentCourse.objects.create(
                student=student,
                course_name=form.cleaned_data['course_name'],
                score=form.cleaned_data['score'],
                course_unit=form.cleaned_data['course_unit']
            )
            return redirect('gpa')

    total_points = sum(c.total_points() for c in courses)
    total_units = sum(c.course_unit for c in courses)

    gpa = round(total_points / total_units, 2) if total_units else 0

    return render(request, 'gpa.html', {
        'student': student,
        'form': form,
        'courses': courses,
        'gpa': gpa
    })
# =========================
# DELETE COURSE
# =========================
def delete_course(request, id):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')

    course = get_object_or_404(StudentCourse, id=id, student_id=student_id)
    course.delete()
    return redirect('gpa')


# =========================
# EDIT COURSE
# =========================
def edit_course(request, id):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')

    course = get_object_or_404(StudentCourse, id=id, student_id=student_id)

    if request.method == "POST":
        form = GPAForm(request.POST)
        if form.is_valid():
            course.course_name = form.cleaned_data['course_name']
            course.score = form.cleaned_data['score']
            course.course_unit = form.cleaned_data['course_unit']
            course.save()
            return redirect('gpa')
    else:
        form = GPAForm(initial={
            'course_name': course.course_name,
            'score': course.score,
            'course_unit': course.course_unit
        })

    return render(request, 'edit_course.html', {'form': form})


# =========================
# DOWNLOAD PDF
# =========================
def download_pdf(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')

    student = get_object_or_404(Student, id=student_id)
    courses = StudentCourse.objects.filter(student=student)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="gpa_report.pdf"'

    p = canvas.Canvas(response)
    y = 800

    # =========================
    # TITLE
    # =========================
    p.setFont("Helvetica-Bold", 16)
    p.drawString(180, y, "GPA REPORT")
    y -= 40

    # =========================
    # STUDENT INFO
    # =========================
    p.setFont("Helvetica", 11)
    p.drawString(50, y, f"Name: {student.name}")
    y -= 20
    p.drawString(50, y, f"Matric: {student.matric}")
    y -= 20
    p.drawString(50, y, f"Department: {student.department}")
    y -= 20
    p.drawString(50, y, f"Programme: {student.programme}")
    y -= 20
    p.drawString(50, y, f"Faculty: {student.faculty}")
    y -= 20
    p.drawString(50, y, f"Level: {student.level}")

    y -= 40

    # =========================
    # TABLE HEADER
    # =========================
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Course")
    p.drawString(170, y, "Score")
    p.drawString(230, y, "Unit")
    p.drawString(280, y, "Grade")
    p.drawString(340, y, "Grade Point")

    y -= 20
    p.line(50, y, 500, y)
    y -= 20

    # =========================
    # TABLE ROWS
    # =========================
    p.setFont("Helvetica", 11)

    for c in courses:
        p.drawString(50, y, c.course_name)
        p.drawString(170, y, str(c.score))
        p.drawString(230, y, str(c.course_unit))
        p.drawString(280, y, c.grade())
        p.drawString(340, y, str(c.grade_point()))

        y -= 20

    # =========================
    # GPA CALCULATION
    # =========================
    gpa = calculate_gpa(courses)

    y -= 30
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, f"FINAL GPA: {gpa}")

    p.save()
    return response

# LOGOUT

def logout_view(request):
    request.session.flush()
    return redirect('login')