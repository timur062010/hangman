from django.urls import path
from . import views

urlpatterns = [
    path('', views.game_list, name='game_list'),
    path('start/', views.start_game, name='start_game'),
    path('play/<int:game_id>/', views.play_game, name='play_game'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]