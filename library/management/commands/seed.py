from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from library.models import Book, MemberProfile

BOOKS = [
    {"title": "Clean Code", "author": "Robert C. Martin", "isbn": "9780132350884", "genre": "Programming", "total_copies": 3},
    {"title": "The Pragmatic Programmer", "author": "Andrew Hunt, David Thomas", "isbn": "9780135957059", "genre": "Programming", "total_copies": 2},
    {"title": "Introduction to Algorithms", "author": "Thomas H. Cormen", "isbn": "9780262046305", "genre": "Computer Science", "total_copies": 2},
    {"title": "The Web Application Hacker's Handbook", "author": "Dafydd Stuttard, Marcus Pinto", "isbn": "9781118026472", "genre": "Security", "total_copies": 1},
    {"title": "Hacking: The Art of Exploitation", "author": "Jon Erickson", "isbn": "9781593271442", "genre": "Security", "total_copies": 2},
    {"title": "1984", "author": "George Orwell", "isbn": "9780451524935", "genre": "Fiction", "total_copies": 4},
    {"title": "To Kill a Mockingbird", "author": "Harper Lee", "isbn": "9780061120084", "genre": "Fiction", "total_copies": 3},
    {"title": "Sapiens", "author": "Yuval Noah Harari", "isbn": "9780062316097", "genre": "History", "total_copies": 2},
    {"title": "Muna Madan", "author": "Laxmi Prasad Devkota", "isbn": "9789993304012", "genre": "Nepali Literature", "total_copies": 5},
    {"title": "Palpasa Cafe", "author": "Narayan Wagle", "isbn": "9789937905282", "genre": "Nepali Literature", "total_copies": 3},
]

# Fake data only, for testing.
MEMBERS = [
    {
        "username": "alice",
        "password": "alice123",
        "email": "alice@example.com",
        "profile": {"phone": "9800000001", "address": "Lakeside, Pokhara", "card_number": "LIB-0001"},
    },
    {
        "username": "bob",
        "password": "bob123",
        "email": "bob@example.com",
        "profile": {"phone": "9800000002", "address": "Jhamsikhel, Lalitpur", "card_number": "LIB-0002"},
    },
]

LIBRARIAN = {"username": "librarian", "password": "librarian123", "email": "librarian@example.com"}


class Command(BaseCommand):
    help = "Seed the database with sample books, members and a librarian"

    def handle(self, *args, **options):
        self.seed_books()
        self.seed_members()
        self.seed_librarian()

    def seed_books(self):
        created_count = 0
        for data in BOOKS:
            _, created = Book.objects.get_or_create(
                isbn=data["isbn"],
                defaults={
                    "title": data["title"],
                    "author": data["author"],
                    "genre": data["genre"],
                    "total_copies": data["total_copies"],
                    "available_copies": data["total_copies"],
                },
            )
            created_count += created
        self.stdout.write(self.style.SUCCESS(f"Books: {created_count} added."))

    def seed_members(self):
        for data in MEMBERS:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={"email": data["email"]},
            )
            if created:
                user.set_password(data["password"])
                user.save()
            MemberProfile.objects.get_or_create(user=user, defaults=data["profile"])
            status = "created" if created else "already exists"
            self.stdout.write(self.style.SUCCESS(f"Member {user.username}: {status}."))

    def seed_librarian(self):
        user, created = User.objects.get_or_create(
            username=LIBRARIAN["username"],
            defaults={"email": LIBRARIAN["email"]},
        )
        if created:
            user.set_password(LIBRARIAN["password"])
            user.save()
        MemberProfile.objects.update_or_create(
            user=user,
            defaults={
                "role": MemberProfile.LIBRARIAN,
                "phone": "9800000000",
                "address": "LibraryHub front desk",
                "card_number": "LIB-STAFF",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Librarian {user.username}: ready."))