from .models import Student, Internship, Preference, Allocation

def run_allocation():
    Allocation.objects.all().delete()
    internships = Internship.objects.filter(is_active=True)
    capacity = {i.id: i.seats for i in internships}
    students = Student.objects.order_by('-cgpa', 'user__id')

    for student in students:
        prefs = Preference.objects.filter(student=student).select_related('internship').order_by('rank')
        allocated_internship = None
        for pref in prefs:
            internship = pref.internship
            if not internship.is_active:
                continue
            if capacity.get(internship.id, 0) <= 0:
                continue
            if student.cgpa < internship.cgpa_cutoff:
                continue
            allocated_internship = internship
            capacity[internship.id] -= 1
            break
        Allocation.objects.create(student=student, internship=allocated_internship)
