from django.db import models

# Create your models here.
from django.contrib.auth.models import User


class CustomerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile'
    )

    mobile = models.CharField(max_length=15)

    address = models.TextField()

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    profile_image = models.ImageField(
        upload_to='profile/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.username