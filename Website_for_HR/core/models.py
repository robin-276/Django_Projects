from django.db import models
from django.contrib.auth.models import AbstractUser

class HRUser(AbstractUser):
    hr_id = models.CharField(max_length=20, unique=True, verbose_name="HR Employee ID")
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'hr_id'
    REQUIRED_FIELDS = ['username', 'email']

    # This fixes the names inside the Admin Panel interface
    class Meta:
        verbose_name = "HR User"
        verbose_name_plural = "HR Users"

    def __str__(self):
        return f"{self.first_name} ({self.hr_id})"