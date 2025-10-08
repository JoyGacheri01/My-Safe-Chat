from django.urls import path
from django.shortcuts import render
from . import views

urlpatterns = [
    path('report/create/', views.create_report, name='create_report'),
    path('reports/', views.report_list, name='report_list'),
    path('report/<int:report_id>/', views.report_detail, name='report_detail'),
    path('report/<int:report_id>/update-status/', views.update_report_status, name='update_report_status'),
    path('report/success/', lambda request: render(request, 'report_success.html'), name='report_success'),
    path('get-subregions/<int:region_id>/', views.get_subregions, name="get_subregions")

]
