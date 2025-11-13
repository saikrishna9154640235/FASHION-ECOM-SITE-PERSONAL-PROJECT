from django.urls import path
from . import views

app_name = "home"   # namespace

urlpatterns = [
    path('', views.Index, name='index'),             # homepage → shows products
    path('success/', views.success, name='success'), # payment success
]
