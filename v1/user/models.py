from django.db import models
from v1.home.models import DefaultAbstract
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, AbstractUser
from .managers import UserManager


# Create your models here.

class User(DefaultAbstract, AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=13, unique=True)
    is_staff = models.BooleanField(default=False)
    email = models.EmailField(max_length=255, blank=True, null=True)

    objects = UserManager()
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    def __str__(self, *args, **kwargs):
        return f"{self.first_name}, {self.last_name}"

