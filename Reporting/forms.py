from django import forms
from .models import Report

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = [
            'victim_name',
            'description',
            'location',
            'region',
            'urgency_level',
            'incident_date',
            'status',
            'is_anonymous',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'incident_date': forms.DateInput(attrs={'type': 'date'}),
            'status': forms.Select(),
        }
        labels = {
            'victim_name': 'Victim Name (optional)',
            'description': 'Description',
            'location': 'Location',
            'region': 'Region',
            'urgency_level': 'Urgency Level',
            'incident_date': 'Date of Incident',
            'status': 'Status',
            'is_anonymous': 'Submit as Anonymous',
        }