from django.urls import path
from . import views

urlpatterns = [
    path('', views.new_game, name='new_game'),
    path('register/', views.register, name='register'),
    path('play/<int:game_id>/', views.play_game, name='play_game'),
    path('guess/<int:game_id>/', views.make_guess, name='make_guess'),
    path('result/<int:game_id>/', views.game_result, name='game_result'),
]