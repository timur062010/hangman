from django.contrib import admin
from .models import Game

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('user', 'word', 'status', 'attempts_left', 'created_at')