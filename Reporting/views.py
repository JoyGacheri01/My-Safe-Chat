from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.conf import settings
from django.http import JsonResponse
from .models import Report, Region, Authority, SubRegion
from .forms import ReportForm


# Create your views here.
def get_subregions(request, region_id):
    subregions = SubRegion.objects.filter(region_id=region_id).values('id', 'name')
    return JsonResponse(list(subregions), safe=False)

def create_report(request):
    regions = Region.objects.all()

    if request.method == 'POST':
        anonymous = request.POST.get('anonymous') == 'true'
        victim_name = '' if anonymous else request.POST.get('victim_name', '')
        description = request.POST.get('description', '').strip()
        region_id = request.POST.get('region')
        subregion_id = request.POST.get('subregion')

        if not (description and region_id and subregion_id):
            messages.error(request, "Please fill in all required fields.")
            return render(request, "report_form.html", {'regions': regions})

        # Get selected subregion as location
        subregion = SubRegion.objects.get(id=subregion_id)

        report = Report.objects.create(
            victim_name=victim_name,
            description=description,
            location=subregion.name,
            region_id=region_id
        )

        # Notify authorities in the region
        region = Region.objects.get(id=region_id)
        authorities = Authority.objects.filter(region=region, is_active=True)

        for authority in authorities:
            send_mail(
                subject=f"New Report Incident in {region.name} - {subregion.name}",
                message=f"A new case has been reported in {subregion.name} ({region.name}):\n{description}",
                from_email="noreply@caseportal.com",
                recipient_list=[authority.email],
                fail_silently=True,
            )

        messages.success(request, "Report submitted successfully.")
        return redirect('report_success')

    return render(request, "report_form.html", {'regions': regions})

    return render(request, "report_form.html", {'regions': [], 'regions': regions})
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

