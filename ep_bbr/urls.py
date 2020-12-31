from django.urls import path

from . import views

urlpatterns = [
    path('', views.submit_index, name='submit_index'),
    path('result/<address_data>', views.result, name='result'),
]