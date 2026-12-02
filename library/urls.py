from django.urls import path
from . import views

urlpatterns = [
    # Books
    path("", views.book_list, name="book_list"),
    path("borrow/<int:book_id>/", views.borrow_book, name="borrow_book"),

    # Accounts
    path("signup/", views.signup, name="signup"),

    # Loans
    path("loans/", views.my_loans, name="my_loans"),
    path("loans/<int:loan_id>/", views.loan_detail, name="loan_detail"),
    path("loans/<int:loan_id>/return/", views.return_book, name="return_book"),

    # Librarian area
    path("librarian/", views.librarian_dashboard, name="librarian_dashboard"),
    path("librarian/books/", views.manage_books, name="manage_books"),
    path("librarian/books/add/", views.book_form, name="book_add"),
    path("librarian/books/<int:book_id>/edit/", views.book_form, name="book_edit"),
    path("librarian/books/<int:book_id>/delete/", views.book_delete, name="book_delete"),
    path("librarian/users/", views.manage_users, name="manage_users"),
    path("librarian/users/<int:user_id>/toggle/", views.toggle_user_active, name="toggle_user_active"),
]