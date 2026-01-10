from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .models import Game, UserProfile
import random

WORDS = [
    'python', 'django', 'hangman', 'computer', 'keyboard', 'monitor', 'mouse', 'screen',
    'code', 'debug', 'internet', 'website', 'network', 'database', 'server', 'client',
    'router', 'switch', 'firewall', 'algorithm', 'function', 'variable', 'package',
    'module', 'compiler', 'interpreter', 'terminal', 'console', 'binary', 'syntax',
    'library', 'framework', 'object', 'class', 'method', 'loop', 'condition', 'string',
    'integer', 'float', 'boolean', 'array', 'list', 'tuple', 'dictionary', 'process',
    'thread', 'virtual', 'memory', 'storage', 'backup', 'restore', 'encryption',
    'security', 'password', 'username', 'session', 'cookie', 'cache', 'request', 'response',
    'upload', 'download', 'cloud', 'processor', 'chipset', 'graphics', 'audio', 'speaker',
    'headphones', 'microphone', 'camera', 'printer', 'scanner', 'keyboard', 'laptop',
    'desktop', 'notebook', 'smartphone', 'tablet', 'charger', 'battery', 'adapter',
    'folder', 'file', 'document', 'picture', 'video', 'music', 'storage', 'system',
    'program', 'application', 'software', 'hardware', 'device', 'platform', 'update',
    'upgrade', 'developer', 'engineer', 'designer', 'administrator', 'tester', 'debugger',
    'compiler', 'editor', 'project', 'version', 'release', 'build', 'plugin', 'extension',
    'monitoring', 'logging', 'deployment', 'container', 'docker', 'kubernetes', 'virtualization',
    'automation', 'robot', 'sensor', 'controller', 'electricity', 'voltage', 'circuit',
    'wire', 'cable', 'connector', 'signal', 'frequency', 'bandwidth', 'protocol',
    'bluetooth', 'wifi', 'ethernet', 'fiber', 'satellite', 'rocket', 'spaceship',
    'planet', 'galaxy', 'universe', 'asteroid', 'meteor', 'comet', 'gravity', 'orbit',
    'weather', 'climate', 'temperature', 'storm', 'tornado', 'hurricane', 'earthquake',
    'mountain', 'river', 'ocean', 'forest', 'desert', 'island', 'volcano', 'valley',
    'animal', 'tiger', 'lion', 'elephant', 'giraffe', 'monkey', 'panda', 'wolf', 'eagle',
    'shark', 'dolphin', 'whale', 'snake', 'lizard', 'spider', 'insect', 'flower',
    'garden', 'tree', 'branch', 'leaf', 'stone', 'metal', 'gold', 'silver', 'diamond',
    'crystal', 'energy', 'power', 'lightning', 'shadow', 'magic', 'dragon', 'sword',
    'shield', 'castle', 'kingdom', 'warrior', 'archer', 'knight', 'wizard', 'battle',
    'victory', 'enemy', 'tower', 'bridge', 'village', 'city', 'king', 'queen', 'prince',
    'princess', 'hero', 'villain', 'quest', 'mission'
]


def get_hangman_art(attempts_left):
    stages = [
        """
   +---+
   |   |
       |
       |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
       |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
   |   |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
  /|   |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
  /|\\  |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
  /|\\  |
  /    |
       |
       |
=========""",
        """
   +---+
   |   |
   O   |
  /|\\  |
  / \\  |
       |
=========""",
    ]
    return stages[6 - attempts_left]

@login_required
def start_game(request):
    word = random.choice(WORDS)
    game = Game.objects.create(user=request.user, word=word)
    
    # Update games played
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    profile.games_played += 1
    profile.save()
    
    return redirect('play_game', game_id=game.id)

@login_required
def play_game(request, game_id):
    game = get_object_or_404(Game, id=game_id, user=request.user)
    if request.method == 'POST':
        letter = request.POST.get('letter', '').lower()
        if letter and len(letter) == 1 and letter.isalpha():
            game.guess_letter(letter)
        return redirect('play_game', game_id=game.id)
    context = {
        'game': game,
        'display_word': game.get_display_word(),
        'guessed': [l for l in game.guessed_letters.split(',') if l],
        'hangman_art': get_hangman_art(game.attempts_left),
        'word': game.word,
    }
    return render(request, 'game/play.html', context)

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('start_game')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('start_game')
        else:
            return render(request, 'registration/login.html', {'error': 'Invalid credentials'})
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def game_list(request):
    games = Game.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'game/list.html', {'games': games})

@login_required
def leaderboard(request):
    profiles = UserProfile.objects.select_related('user').order_by('-score')[:50]
    return render(request, 'game/leaderboard.html', {'profiles': profiles})