from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Count
from django.utils import timezone
import csv
import json

from .models import Job
from .forms import SignupForm, JobForm, SearchForm


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'auth/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'auth/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard(request):
    jobs = Job.objects.filter(user=request.user)

    # Stats
    total = jobs.count()
    applied = jobs.filter(status='Applied').count()
    interview = jobs.filter(status='Interview').count()
    offered = jobs.filter(status='Offered').count()
    rejected = jobs.filter(status='Rejected').count()

    # Chart data
    status_data = {
        'labels': ['Applied', 'Interview', 'Offered', 'Rejected'],
        'values': [applied, interview, offered, rejected],
    }

    # Monthly trend (last 6 months)
    from datetime import date, timedelta
    from collections import defaultdict
    monthly = defaultdict(int)
    for job in jobs:
        key = job.applied_date.strftime('%b %Y')
        monthly[key] += 1

    recent_jobs = jobs[:5]

    context = {
        'total': total,
        'applied': applied,
        'interview': interview,
        'offered': offered,
        'rejected': rejected,
        'status_data': json.dumps(status_data),
        'monthly_data': json.dumps(dict(monthly)),
        'recent_jobs': recent_jobs,
    }
    return render(request, 'tracker/dashboard.html', context)


@login_required
def job_list(request):
    jobs = Job.objects.filter(user=request.user)
    form = SearchForm(request.GET)

    if form.is_valid():
        query = form.cleaned_data.get('query')
        status_filter = form.cleaned_data.get('status_filter')
        if query:
            jobs = jobs.filter(company__icontains=query) | jobs.filter(role__icontains=query)
            jobs = jobs.filter(user=request.user)
        if status_filter:
            jobs = jobs.filter(status=status_filter)

    return render(request, 'tracker/job_list.html', {'jobs': jobs, 'form': form})


@login_required
def add_job(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            job.save()
            messages.success(request, f'Job at {job.company} added successfully!')
            return redirect('job_list')
    else:
        form = JobForm()
    return render(request, 'tracker/job_form.html', {'form': form, 'title': 'Add Job'})


@login_required
def edit_job(request, pk):
    job = get_object_or_404(Job, pk=pk, user=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('job_list')
    else:
        form = JobForm(instance=job)
    return render(request, 'tracker/job_form.html', {'form': form, 'title': 'Edit Job'})


@login_required
def delete_job(request, pk):
    job = get_object_or_404(Job, pk=pk, user=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('job_list')
    return render(request, 'tracker/confirm_delete.html', {'job': job})


@login_required
def download_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="job_applications.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID', 'Company', 'Role', 'Applied Date', 'Status', 'Notes'])

    jobs = Job.objects.filter(user=request.user)
    for job in jobs:
        writer.writerow([job.id, job.company, job.role, job.applied_date, job.status, job.notes or ''])

    return response