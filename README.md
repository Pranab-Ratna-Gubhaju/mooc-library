# LibraryHub

A small Django library app for the Cyber Security Base course project. It contains intentional security flaws from the [OWASP Top 10 (2021)](https://owasp.org/Top10/), so don't deploy it.

## Requirements

- Python 3.12 or newer
- Git

## Setup

```bash
git clone https://github.com/Pranab-Ratna-Gubhaju/mooc-library.git
cd mooc-library

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py seed
```

`seed` adds sample books and the test accounts below. It's safe to run more than once.

## Run

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Test accounts

| Username    | Password       | Role      |
|-------------|----------------|-----------|
| `alice`     | `alice123`     | Member    |
| `bob`       | `bob123`       | Member    |
| `librarian` | `librarian123` | Librarian |

The librarian dashboard is at http://127.0.0.1:8000/librarian/

## Flaws and fixes (OWASP Top 10 2021)

| OWASP 2021 | Flaw | Location |
|---|---|---|
| A01 Broken Access Control | Any logged-in member can use the librarian pages | `library/views.py`, `librarian_required` |
| A01 Broken Access Control | Any user can view another member's loan by changing the ID in the URL | `library/views.py`, `loan_detail` |
| A02 Cryptographic Failures | Members' phone, address and card number are stored in plaintext | `library/models.py`, `MemberProfile` |
| A03 Injection | Book search is vulnerable to SQL injection | `library/views.py`, `book_list` |
| A07 Identification and Authentication Failures | No limit on failed login attempts (brute force) | `library/views.py`, `login_view` |
| A07 Identification and Authentication Failures | Password validators are disabled, so weak passwords are accepted | `libraryhub/settings.py`, `AUTH_PASSWORD_VALIDATORS` |
| A09 Security Logging and Monitoring Failures | Logins, denied access and librarian actions aren't logged | `libraryhub/settings.py`, `LOGGING`; `library/views.py` |

Each flaw is marked in the code with a `FLAW` comment. The fix is directly below it, commented out with `FIX`. To try a fix, uncomment those lines and restart the server.
