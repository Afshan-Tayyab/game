from django.db import models
from django.contrib.auth.models import User
import random

class Game(models.Model):
    STATUS_CHOICES = [
        ('active', 'Game in progress'),
        ('won', 'Player won'),
        ('lost', 'Player lost'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy - 4 pegs, 6 colors'),
        ('medium', 'Medium - 5 pegs, 7 colors'),
        ('hard', 'Hard - 6 pegs, 8 colors'),
    ]
    
    player = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    
    secret_code = models.CharField(max_length=10, default='')
    max_attempts = models.IntegerField(default=10)
    attempts_used = models.IntegerField(default=0)
    pegs_count = models.IntegerField(default=4)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def generate_secret_code(self):
        colors = ['R', 'G', 'B', 'Y', 'P', 'O', 'C', 'M']
        available_colors = colors[:6] if self.difficulty == 'easy' else colors[:7] if self.difficulty == 'medium' else colors[:8]
        
        code = ''
        for i in range(self.pegs_count):
            code += random.choice(available_colors)
        
        self.secret_code = code
        self.save()
        return code
    
    def check_guess(self, guess):
        secret = list(self.secret_code)
        guess_list = list(guess)
        
        black = 0
        white = 0
        
        for i in range(len(secret)):
            if guess_list[i] == secret[i]:
                black += 1
                secret[i] = None
                guess_list[i] = None
        
        for i in range(len(secret)):
            if guess_list[i] is not None and guess_list[i] in secret:
                white += 1
                index = secret.index(guess_list[i])
                secret[index] = None
        
        return black, white

class Guess(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='guesses')
    attempt_number = models.IntegerField()
    guess_code = models.CharField(max_length=10)
    black_pegs = models.IntegerField()
    white_pegs = models.IntegerField()
    made_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['attempt_number']
