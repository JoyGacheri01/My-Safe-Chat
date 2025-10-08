from django.db import models
from django.utils import timezone
from cryptography.fernet import Fernet
from django.conf import settings
import base64
# Create your models here.
class EncryptedField(models.TextField):
    def get_cipher(self):
        key = settings.ENCRYPTION_KEY.encode() if isinstance(settings.ENCRYPTION_KEY, str) else settings.ENCRYPTION_KEY
        return Fernet(key)
    def get_prep_value(self, value):
        if value is None:
            return value
        cipher = self.get_cipher()
        return cipher.encrypt(value.encode()).decode()
    
    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        cipher = self.get_cipher()
        return cipher.decrypt(value.encode()).decode()
    


class Region(models.Model):
    name = models.CharField(max_length=100)

    def __str__ (self):
        return self.name
    
class SubRegion(models.Model):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="subregions")
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.region.name}"
class Authority(models.Model):
    name = models.CharField(max_length=100)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='authorities')
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    role = models.CharField(max_length=100, default= 'Officer')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.region.name}"

class Report(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Under Review', 'Under Review'),
        ('Resolved', 'Resolved'),   
    ]
    #Sensitive fields (encrypted)

    victim_name = EncryptedField(blank=True, null=True, help_text="Optional - encrypted")
    description = EncryptedField(help_text="Incident details - encrypted")

    location = models.CharField(max_length=50)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, null=True, blank=True)
    urgency_level = models.CharField(max_length=50)
    incident_date = models.DateField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(default=timezone.now)

    is_anonymous = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        permissions = [
            ("view_sensitive_data", "Can view report details"),
            ("assign_reports", "Can assign reports to authorities"),
        ]
    def __str__(self):
        return f"Report {self.id} - {self.status}"
    
    def get_assigned_authorities(self):
        if self.region:
            return self.region.authorities.filter(is_active=True).first()
        return None

