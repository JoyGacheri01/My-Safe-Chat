from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.conf import settings

from .models import Report, Region, Authority
from .forms import ReportForm


# Create your views here.
def create_report(request):
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save()
            region = report.region
            authorities = Authority.objects.filter(region=region, is_active=True)
            for authority in authorities:
                send_mail(
                    subject=f"New Report Incident in {region.name}",
                    message=f"A new case has been reported:\n{report.description}",
                    from_email="noreply@caseportal.com",
                    recipient_list=[authority.email],
                    fail_silently=True,
                )
            messages.success(request, "Report submitted successfully.")
            return redirect('report_success')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ReportForm()
    return render(request, "report_form.html", {'form': form})

#@login_required
@permission_required('Reporting.view_sensitive_data', raise_exception=True)
def report_list(request):
    reports = Report.objects.all()
    return render(request, "report_list.html", {'reports': reports})

#@login_required
@permission_required('Reporting.view_sensitive_data', raise_exception=True)
def report_detail(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    return render(request, "report_detail.html", {'report': report})

#@login_required
@permission_required('Reporting.assign_reports', raise_exception=True)
def update_report_status(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Report.STATUS_CHOICES):
            report.status = status
            report.save()
            messages.success(request, "Report status updated.")
        else:
            messages.error(request, "Invalid status.")
        return redirect('report_detail', report_id=report.id)
    return render(request, "update_report_status.html", {'report': report, 'status_choices': Report.STATUS_CHOICES})