from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.post_list, name='post_list'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/create/', views.post_create, name='post_create'),
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),

    path('my-responses/', views.my_responses, name='my_responses'),
    path('response/<int:pk>/accept/', views.response_accept, name='response_accept'),
    path('response/<int:pk>/delete/', views.response_delete, name='response_delete'),

    path('register/', views.register_view, name='register'),
    path('confirm-code/', views.confirm_code_view, name='confirm_code'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
