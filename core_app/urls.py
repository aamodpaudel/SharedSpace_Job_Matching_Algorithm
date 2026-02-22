from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/matches/', views.matches, name='matches'),
    path('dashboard/jobs/', views.jobs, name='jobs'),
    path('dashboard/tracker/', views.tracker, name='tracker'),
    path('dashboard/resume/', views.resume, name='resume'),
    path('make-admin/', views.make_admin, name='make_admin'),
]
