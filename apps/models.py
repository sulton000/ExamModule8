import re
import uuid

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.base_user import BaseUserManager
from django.db.models import Model, Func, UUIDField, DateTimeField, CharField, TextChoices, OneToOneField, CASCADE
from rest_framework.exceptions import ValidationError


class CustomBaseUserManager(BaseUserManager):

    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError("Telefon raqam bolishi shart!")
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser bolishi shart is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser bolsihi shart is_superuser=True.")

        return self.create_user(phone, password, **extra_fields)


class GenRandomUUID(Func):

    function = "gen_random_uuid"
    template = "%(function)s()"
    output_field = UUIDField()


class UUIDBaseModel(Model):
    id = UUIDField(primary_key=True, db_default=GenRandomUUID(), default=uuid.uuid4(), editable=False)

    class Meta:
        abstract = True


class CreatedBaseModel(UUIDBaseModel):
    updated_at = DateTimeField(auto_now=True)
    created_at = DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class User(AbstractUser, UUIDBaseModel):
    class Type(TextChoices):
        ADMIN = 'admin', 'Admin'
        STUDENT = 'student', 'Student'

    phone = CharField(max_length=15, unique=True)
    type = CharField(max_length=10, choices=Type.choices, default=Type.STUDENT)
    username = None
    email = None

    objects = CustomBaseUserManager()

    REQUIRED_FIELDS = []
    USERNAME_FIELD = 'phone'

    def check_phone(self):
        digits = re.findall(r'\d', self.phone)
        if len(digits) < 9:
            raise ValidationError('Phone number must be at least 9 digits')

        phone = ''.join(digits)
        self.phone = phone.removeprefix('998')

    def save(self, *, force_insert=False, force_update=False, using=None, update_fields=None):
        self.check_phone()
        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)


class Question(UUIDBaseModel):
    class Level(TextChoices):
        BASIC = 'basic', 'Basic'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    question = CharField(max_length=250)
    level = CharField(max_length=15, null=True, choices=Level.choices)


class Answer(UUIDBaseModel):
    answer1 = CharField(max_length=255)
    answer2 = CharField(max_length=255)
    answer3 = CharField(max_length=255)
    correct_answer = CharField(max_length=255)
    question = OneToOneField('apps.Question', CASCADE)
