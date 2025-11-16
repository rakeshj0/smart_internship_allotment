from django.db import models
from django.contrib.auth.models import User

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2)
    department = models.CharField(max_length=100, blank=True)
    semester = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} ({self.cgpa})"

class Organization(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Internship(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    skills = models.TextField()
    stipend = models.CharField(max_length=100, blank=True)
    cgpa_cutoff = models.DecimalField(max_digits=4, decimal_places=2)
    seats = models.IntegerField(default=1)
    ppo_chance = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} @ {self.organization.name}"

class Preference(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    internship = models.ForeignKey(Internship, on_delete=models.CASCADE)
    rank = models.PositiveIntegerField()

    class Meta:
        unique_together = ('student', 'rank')
        ordering = ['rank']

    def __str__(self):
        return f"{self.student} -> {self.internship} (Rank {self.rank})"

class Allocation(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    internship = models.ForeignKey(Internship, on_delete=models.SET_NULL, null=True, blank=True)
    allocated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} -> {self.internship or 'Not Allotted'}"

class Grievance(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('resolved', 'Resolved'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    allocation = models.ForeignKey(Allocation, on_delete=models.CASCADE)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    admin_comment = models.TextField(blank=True)

    def __str__(self):
        return f"Grievance by {self.student} - {self.status}"
