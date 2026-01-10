from django.db import models
from django.contrib.auth.models import User

class Game(models.Model):
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing'),
        ('won', 'Won'),
        ('lost', 'Lost'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    word = models.CharField(max_length=100)
    guessed_letters = models.CharField(max_length=100, default='')  # comma separated
    attempts_left = models.IntegerField(default=6)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ongoing')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_display_word(self):
        return ''.join([letter if letter in self.guessed_letters else '_' for letter in self.word])
    
    def guess_letter(self, letter):
        if letter in self.guessed_letters:
            return False  # already guessed
        self.guessed_letters += letter + ','
        if letter not in self.word:
            self.attempts_left -= 1
        if self.attempts_left <= 0:
            self.status = 'lost'
        elif all(l in self.guessed_letters for l in self.word):
            self.status = 'won'
            # Update user profile score
            profile, created = UserProfile.objects.get_or_create(user=self.user)
            profile.score += 1
            profile.games_won += 1
            profile.save()
            
        self.save()
        return True

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    score = models.IntegerField(default=0)
    games_won = models.IntegerField(default=0)
    games_played = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

# Signal to create/update UserProfile when User is created/updated
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()