from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

# Create your models here.

def default_due_date():
    return timezone.now() + timedelta(days=14)

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    genre = models.CharField(max_length=100, blank=True)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title} by {self.author}"

class MemberProfile(models.Model):
    MEMBER = "member"
    LIBRARIAN = "librarian"
    ROLE_CHOICES = [
        (MEMBER, "Member"),
        (LIBRARIAN, "Librarian"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=MEMBER)
    # A02 flaw: sensitive data stored in plaintext.
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    card_number = models.CharField(max_length=20)

    def __str__(self):
        return f"Profile of {self.user.username}"

class Loan(models.Model):
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name="loans")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans")
    borrowed_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(default=default_due_date)
    returned_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_returned(self):
        return self.returned_at is not None

    def __str__(self):
        return f"{self.member.username} → {self.book.title}"

