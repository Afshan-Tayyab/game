from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from .models import Game, Guess

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('new_game')
    else:
        form = UserCreationForm()
    return render(request, 'game/register.html', {'form': form})

@login_required
def new_game(request):
    difficulty = request.GET.get('difficulty', 'easy')
    
    config = {
        'easy': {'pegs': 4, 'max_attempts': 10},
        'medium': {'pegs': 5, 'max_attempts': 12},
        'hard': {'pegs': 6, 'max_attempts': 15},
    }
    
    cfg = config[difficulty]
    
    game = Game.objects.create(
        player=request.user,
        difficulty=difficulty,
        pegs_count=cfg['pegs'],
        max_attempts=cfg['max_attempts']
    )
    
    game.generate_secret_code()
    
    return redirect('play_game', game_id=game.id)

@login_required
def play_game(request, game_id):
    game = get_object_or_404(Game, id=game_id, player=request.user)
    
    if game.status != 'active':
        return redirect('game_result', game_id=game.id)
    
    guesses = game.guesses.all()
    
    color_map = {
        'R': ('R', '🔴 Red'),
        'G': ('G', '🟢 Green'),
        'B': ('B', '🔵 Blue'),
        'Y': ('Y', '🟡 Yellow'),
        'P': ('P', '🟣 Purple'),
        'O': ('O', '🟠 Orange'),
        'C': ('C', '💠 Cyan'),
        'M': ('M', '🟪 Magenta'),
    }
    
    available_colors = list(color_map.values())[:game.pegs_count + 2]
    
    context = {
        'game': game,
        'guesses': guesses,
        'remaining_attempts': game.max_attempts - game.attempts_used,
        'colors': available_colors,
        'pegs_range': range(game.pegs_count),
    }
    
    return render(request, 'game/play.html', context)

@login_required
def make_guess(request, game_id):
    if request.method != 'POST':
        return redirect('play_game', game_id=game_id)
    
    game = get_object_or_404(Game, id=game_id, player=request.user)
    
    if game.status != 'active':
        return redirect('game_result', game_id=game.id)
    
    guess = request.POST.get('guess', '')
    
    if len(guess) != game.pegs_count:
        return redirect('play_game', game_id=game.id)
    
    black, white = game.check_guess(guess)
    
    Guess.objects.create(
        game=game,
        attempt_number=game.attempts_used + 1,
        guess_code=guess,
        black_pegs=black,
        white_pegs=white
    )
    
    game.attempts_used += 1
    game.save()
    
    if black == game.pegs_count:
        game.status = 'won'
        game.save()
        return redirect('game_result', game_id=game.id)
    
    if game.attempts_used >= game.max_attempts:
        game.status = 'lost'
        game.save()
        return redirect('game_result', game_id=game.id)
    
    return redirect('play_game', game_id=game.id)

@login_required
def game_result(request, game_id):
    game = get_object_or_404(Game, id=game_id, player=request.user)
    
    color_names = {
        'R': '🔴 Red', 'G': '🟢 Green', 'B': '🔵 Blue',
        'Y': '🟡 Yellow', 'P': '🟣 Purple', 'O': '🟠 Orange',
        'C': '💠 Cyan', 'M': '🟪 Magenta'
    }
    
    secret_display = [color_names.get(c, c) for c in game.secret_code]
    
    context = {
        'game': game,
        'secret_display': secret_display,
        'secret_code': game.secret_code,
    }
    
    return render(request, 'game/result.html', context)
