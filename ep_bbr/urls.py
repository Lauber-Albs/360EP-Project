from django.urls import path

from . import views

urlpatterns = [
    path('', views.submit_index, name='submit_index'),
    path('result/', views.result, name='result'),
    path('result-failed/', views.result_failed, name='result_failed'),
    path('contact/', views.contact, name="contact"),
]