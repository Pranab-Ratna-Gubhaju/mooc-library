from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from library.models import Book


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False)
    phone = forms.CharField(max_length=20)
    address = forms.CharField(max_length=255)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "genre", "total_copies", "available_copies"]

    def clean(self):
        cleaned = super().clean()
        total = cleaned.get("total_copies")
        available = cleaned.get("available_copies")
        if total is not None and available is not None and available > total:
            raise forms.ValidationError("Available copies can't be more than total copies.")
        return cleaned