from django.urls import path

from . import views

urlpatterns = [
    # 인증
    path('', views.my_tickets, name='my_tickets'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # 일반 사용자
    path('buy/manual/', views.buy_manual, name='buy_manual'),
    path('buy/auto/', views.buy_auto, name='buy_auto'),

    # 관리자
    path('staff/tickets/', views.admin_tickets, name='admin_tickets'),
    path('staff/draw/', views.draw_lottery, name='draw_lottery'),
    path('staff/winners/', views.winners, name='winners'),
]
