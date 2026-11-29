
import csv

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.contrib.auth import logout

from .models import JobApplication
from .forms import JobApplicationForm
from .user_forms import RegistrationForm, ProfileForm


@login_required
def job_list(request):
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    # Display only the logged-in user's applications
    applications = JobApplication.objects.filter(user=request.user)

    # Search by company name or job title
    if search_query:
        applications = applications.filter(
            Q(company_name__icontains=search_query) |
            Q(job_title__icontains=search_query)
        )

    # Dashboard statistics
    total_applications = applications.count()
    applied = applications.filter(status='APPLIED').count()
    assessments = applications.filter(status='ASSESSMENT').count()
    interviews = applications.filter(status='INTERVIEW').count()
    offers = applications.filter(status='SELECTED').count()
    rejected = applications.filter(status='REJECTED').count()

    # Validate status filter
    valid_statuses = [
        'APPLIED',
        'ASSESSMENT',
        'INTERVIEW',
        'SELECTED',
        'REJECTED',
    ]

    if status_filter in valid_statuses:
        applications = applications.filter(status=status_filter)
    else:
        status_filter = ''

    # Sort newest applications first
    applications = applications.order_by('-application_date')

    # Pagination: 5 applications per page
    paginator = Paginator(applications, 5)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'applications': page_obj.object_list,
        'page_obj': page_obj,

        'total_applications': total_applications,
        'applied': applied,
        'assessments': assessments,
        'interviews': interviews,
        'offers': offers,
        'rejected': rejected,

        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(request, 'applications/job_list.html', context)


@login_required
def export_applications_csv(request):
    applications = JobApplication.objects.filter(
        user=request.user
    ).order_by('-application_date')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = (
        'attachment; filename="applytrack_applications.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Company Name',
        'Job Title',
        'Location',
        'Job Type',
        'Salary',
        'Application Date',
        'Status',
        'Job Description',
        'Job Link',
    ])

    for application in applications:
        writer.writerow([
            application.company_name,
            application.job_title,
            application.job_location,
            application.job_type,
            application.salary,
            application.application_date,
            application.get_status_display(),
            application.job_description,
            application.job_link,
        ])

    return response


@login_required
def add_application(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()

            return redirect('job_list')
    else:
        form = JobApplicationForm()

    return render(
        request,
        'applications/add_application.html',
        {'form': form}
    )


@login_required
def edit_application(request, pk):
    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':
        form = JobApplicationForm(
            request.POST,
            instance=application
        )

        if form.is_valid():
            form.save()
            return redirect('job_list')
    else:
        form = JobApplicationForm(instance=application)

    return render(
        request,
        'applications/edit_application.html',
        {'form': form, 'application': application}
    )


@login_required
def delete_application(request, pk):
    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':
        application.delete()
        return redirect('job_list')

    return render(
        request,
        'applications/delete_application.html',
        {'application': application}
    )


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('job_list')

    else:
        form = RegistrationForm()

    return render(
        request,
        'applications/register.html',
        {'form': form}
    )


@login_required
def account_settings(request):

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)

        if form.is_valid():
            form.save()
            messages.success(request, 'Account details updated successfully!')
            return redirect('account_settings')

    else:
        form = ProfileForm(instance=request.user)

    return render(
        request,
        'applications/account_settings.html',
        {'form': form}
    )


@login_required
def change_password(request):

    if request.method == 'POST':
        form = PasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password has been changed successfully."
            )

            return redirect('account_settings')

    else:
        form = PasswordChangeForm(user=request.user)

    return render(
        request,
        'applications/change_password.html',
        {'form': form}
    )

@login_required
def delete_account(request):

    if request.method == 'POST':
        user = request.user

        logout(request)
        user.delete()

        messages.success(
            request,
            "Your account has been deleted successfully."
        )

        return redirect('login')

    return render(
        request,
        'applications/delete_account.html'
    )