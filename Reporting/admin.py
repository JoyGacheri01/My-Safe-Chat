from django.contrib import admin
from .models import Report, Region, Authority, SubRegion

# Register your models here.

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'location', 'status', 'region', 'created_at')
    list_filter = ('status', 'created_at', 'region')
    search_fields = ('location', 'description')

admin.site.register(Region)
admin.site.register(Authority)
admin.site.register(SubRegion)

