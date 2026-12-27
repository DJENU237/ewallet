from django.db import models

class Currency(models.Model):
    # Modèle temporaire pour débloquer transfers - à compléter par l'équipe exchange
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=50)
    symbol = models.CharField(max_length=10, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code