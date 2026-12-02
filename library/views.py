import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.db.models import Q, Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from .forms import BookForm, SignUpForm
from .models import Book, Loan, MemberProfile

# FLAW A09 (Security Logging and Monitoring Failures): no security events are
# logged anywhere in this file. Each "FIX A09" comment below shows what to log.
# Never log passwords, session IDs or personal data (phone, address).
# %r is used for usernames so newlines are escaped and can't fake extra log lines.

# FIX A09: the logger configured by LOGGING in libraryhub/settings.py.
# security_log = logging.getLogger("library.security")

def librarian_required(view_func):
    def wrapper(request, *args, **kwargs):
        # FLAW A01 (Broken Access Control): the role check below is commented out,
        # so any logged-in member can open the librarian pages.

        # FIX A01: only librarians may continue.
        # if request.user.profile.role != "librarian":
        #     # FIX A09: record the denied attempt.
        #     security_log.warning(
        #         "Access denied: user=%r path=%s", request.user.username, request.path
        #     )
        #     return HttpResponseForbidden("Librarians only.")

        return view_func(request, *args, **kwargs)

    return wrapper

# Create your views here.
def book_list(request):
    query = request.GET.get("q", "")

    # FLAW A03 (Injection): user input is pasted directly into the SQL string.
    if query:
        sql = (
            "SELECT * FROM library_book "
            "WHERE available_copies > 0 "
            "AND (title LIKE '%" + query + "%' OR author LIKE '%" + query + "%')"
        )
        books = Book.objects.raw(sql)
    else:
        books = Book.objects.filter(available_copies__gt=0)

    # FIX A03: use the ORM, which escapes user input automatically.
    # books = Book.objects.filter(available_copies__gt=0)
    # if query:
    #     books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))

    return render(request, "library/book_list.html", {"books": books, "query": query})

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            MemberProfile.objects.create(
                user=user,
                phone=form.cleaned_data["phone"],
                address=form.cleaned_data["address"],
                card_number=f"LIB-{user.id:04d}",
            )
            login(request, user)
            return redirect("book_list")
    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {"form": form})

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_SECONDS = 300  # 5 minutes


def login_view(request):
    # FLAW A07 (Identification and Authentication Failures):
    # there is no limit on failed login attempts, so an attacker can
    # guess passwords forever (brute force).
    if request.method == "POST":
        username = request.POST.get("username", "")
        # Client IP, used by the A07 and A09 fixes. REMOTE_ADDR is used instead of
        # X-Forwarded-For, which the client can fake.
        ip = request.META.get("REMOTE_ADDR", "")

        # FIX A07: block further attempts after too many failures.
        # The counter is keyed by IP address + username, so an attacker on another
        # machine can't lock a real user out of their account on purpose.
        # cache_key = f"login_attempts_{ip}_{username}"
        # attempts = cache.get(cache_key, 0)
        # if attempts >= MAX_LOGIN_ATTEMPTS:
        #     # FIX A09: record the blocked attempt.
        #     security_log.warning("Login blocked (locked out): username=%r ip=%s", username, ip)
        #     form = AuthenticationForm(request)
        #     return render(request, "registration/login.html", {"form": form, "locked": True})

        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            # FIX A07: reset the counter after a successful login.
            # cache.delete(cache_key)
            # FIX A09: record the successful login.
            # security_log.info("Login succeeded: username=%r ip=%s", username, ip)
            login(request, form.get_user())
            return redirect("book_list")

        # FIX A09: record the failed login.
        # security_log.warning("Login failed: username=%r ip=%s", username, ip)

        # FIX A07: count this failed attempt.
        # cache.set(cache_key, attempts + 1, LOCKOUT_SECONDS)
    else:
        form = AuthenticationForm(request)

    return render(request, "registration/login.html", {"form": form})

@login_required
@require_POST
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if book.available_copies > 0:
        Loan.objects.create(member=request.user, book=book)
        book.available_copies -= 1
        book.save()
        messages.success(request, f"You borrowed {book.title}. It's due in 14 days.")
    else:
        messages.error(request, f"Sorry, no copies of {book.title} are left.")

    return redirect("book_list")


@login_required
def my_loans(request):
    loans = Loan.objects.filter(member=request.user).order_by("-borrowed_at")
    return render(request, "library/my_loans.html", {"loans": loans})


@login_required
def loan_detail(request, loan_id):
    # FLAW A01 (Broken Access Control): the loan is fetched by ID only,
    # so any logged-in user can view any other member's loan by changing the URL.
    loan = get_object_or_404(Loan, id=loan_id)

    # FIX A01: only fetch the loan if it belongs to the logged-in user.
    # loan = get_object_or_404(Loan, id=loan_id, member=request.user)

    return render(request, "library/loan_detail.html", {"loan": loan})


@login_required
@require_POST
def return_book(request, loan_id):
    loan = get_object_or_404(Loan, id=loan_id, member=request.user)

    if loan.is_returned:
        messages.error(request, f"{loan.book.title} was already returned.")
    else:
        loan.returned_at = timezone.now()
        loan.save()
        loan.book.available_copies += 1
        loan.book.save()
        messages.success(request, f"You returned {loan.book.title}.")

    return redirect("my_loans")





@login_required
@librarian_required
def librarian_dashboard(request):
    context = {
        "book_count": Book.objects.count(),
        "member_count": User.objects.filter(profile__role="member").count(),
        "active_loans": Loan.objects.filter(returned_at__isnull=True).order_by("due_date"),
    }
    return render(request, "library/librarian/dashboard.html", context)


@login_required
@librarian_required
def manage_books(request):
    books = Book.objects.all().order_by("title")
    return render(request, "library/librarian/books.html", {"books": books})


@login_required
@librarian_required
def book_form(request, book_id=None):
    book = get_object_or_404(Book, id=book_id) if book_id else None

    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            saved = form.save()
            action = "updated" if book else "added"
            # FIX A09: record which librarian changed the catalogue.
            # security_log.info(
            #     "Book %s: id=%s by user=%r", action, saved.id, request.user.username
            # )
            messages.success(request, f"{saved.title} was {action}.")
            return redirect("manage_books")
    else:
        form = BookForm(instance=book)

    return render(request, "library/librarian/book_form.html", {"form": form, "book": book})


@login_required
@librarian_required
@require_POST
def book_delete(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    title = book.title
    book.delete()
    # FIX A09: record the deletion.
    # security_log.info("Book deleted: id=%s by user=%r", book_id, request.user.username)
    messages.success(request, f"{title} was deleted.")
    return redirect("manage_books")


@login_required
@librarian_required
def manage_users(request):
    members = (
        User.objects.filter(profile__role="member")
        .annotate(active_loans=Count("loans", filter=Q(loans__returned_at__isnull=True)))
        .order_by("username")
    )
    return render(request, "library/librarian/users.html", {"members": members})


@login_required
@librarian_required
@require_POST
def toggle_user_active(request, user_id):
    member = get_object_or_404(User, id=user_id, profile__role="member")
    member.is_active = not member.is_active
    member.save()
    state = "reactivated" if member.is_active else "deactivated"
    # FIX A09: record the account change.
    # security_log.info(
    #     "Member %s: username=%r by user=%r", state, member.username, request.user.username
    # )
    messages.success(request, f"{member.username} was {state}.")
    return redirect("manage_users")
