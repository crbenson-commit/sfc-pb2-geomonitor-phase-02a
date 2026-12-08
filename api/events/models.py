from django.db import models

class Event(models.Model):
    usgs_id = models.CharField(max_length=20, unique=True)
    magnitude = models.FloatField()
    place = models.CharField(max_length=255)
    time = models.CharField(max_length=30)
    longitude = models.FloatField()
    latitude = models.FloatField()
    detail_url = models.CharField(max_length=50)
    felt = models.IntegerField(default=0)
    tsunami = models.BooleanField(default=False)
    alert = models.CharField(max_length=10, default="")
# Create your models here.

def __str__(self):
    return f"M{self.magnitude} — {self.place}"
