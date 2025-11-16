from django import forms
from django.contrib.auth.models import User
from .models import Student, Organization, Grievance

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['cgpa', 'department', 'semester']

class OrganizationProfileForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ['name', 'description']

class PreferenceForm(forms.Form):
    def __init__(self, *args, **kwargs):
        internships = kwargs.pop('internships')
        super().__init__(*args, **kwargs)
        for internship in internships:
            self.fields[f'rank_{internship.id}'] = forms.IntegerField(
                required=False,
                min_value=1,
                label=f"Rank for {internship.title} @ {internship.organization.name}",
                help_text="Leave blank if you are not interested in this internship."
            )

class GrievanceForm(forms.ModelForm):
    class Meta:
        model = Grievance
        fields = ['reason']
        widgets = {'reason': forms.Textarea(attrs={'rows': 4})}
