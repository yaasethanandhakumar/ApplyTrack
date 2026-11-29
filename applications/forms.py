
from django import forms
from django.utils import timezone

from .models import JobApplication



class JobApplicationForm(forms.ModelForm):

    class Meta:
        model = JobApplication

        fields = [
            'company_name',
            'job_title',
            'job_location',
            'job_type',
            'salary',
            'application_date',
            'status',
            'job_description',
            'job_link',
        ]

        widgets = {
            'application_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'job_description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }

    def clean_company_name(self):
        company_name = self.cleaned_data['company_name'].strip()

        if not company_name:
            raise forms.ValidationError(
                "Company name cannot be empty."
            )

        return company_name

    def clean_job_title(self):
        job_title = self.cleaned_data['job_title'].strip()

        if not job_title:
            raise forms.ValidationError(
                "Job title cannot be empty."
            )

        return job_title

    def clean_job_location(self):
        job_location = self.cleaned_data['job_location'].strip()

        if not job_location:
            raise forms.ValidationError(
                "Job location cannot be empty."
            )

        return job_location

    def clean_job_type(self):
        job_type = self.cleaned_data['job_type'].strip()

        if not job_type:
            raise forms.ValidationError(
                "Job type cannot be empty."
            )

        return job_type

    def clean_salary(self):
        salary = self.cleaned_data.get('salary')

        if salary is not None:
            if salary < 0:
                raise forms.ValidationError(
                    "Salary cannot be negative."
                )

            if salary >= 10000000000:
                raise forms.ValidationError(
                    "Salary cannot exceed 10 digits before the decimal point."
                )

        return salary

    def clean_application_date(self):
        application_date = self.cleaned_data['application_date']

        if application_date > timezone.localdate():
            raise forms.ValidationError(
                "Application date cannot be in the future."
            )

        return application_date
