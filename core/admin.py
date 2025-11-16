from django.contrib import admin
from .models import Student, Organization, Internship, Preference, Allocation, Grievance

admin.site.register(Student)
admin.site.register(Organization)
admin.site.register(Internship)
admin.site.register(Preference)
admin.site.register(Allocation)
admin.site.register(Grievance)
