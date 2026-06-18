from django.db import models

class GSTItem(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100)
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2)

    def __str__(self):
        return self.name