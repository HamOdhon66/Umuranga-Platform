# UMURANGA

## Introduction

UMURANGA is a web platform that connects people who need services with skilled workers in their communities. It helps clients find local professionals such as plumbers, electricians, carpenters, cleaners and mechanics.

Workers can create profiles to share their services, experience, location and typical rate. Clients can search for workers, post a job request, and follow the request as the worker responds and completes the job. After a completed job, the client can leave a rating and review.

UMURANGA aims to make it easier for people to find reliable help while giving skilled workers more ways to reach potential clients. The project is built with Django, HTML, CSS and an SQLite database.

## Main features

- Create an account as a client or a worker.
- Browse workers and search by service or location.
- Create and update a worker profile.
- Post a service request or contact a specific worker.
- Accept a request, update its progress and mark it complete.
- Rate and review completed work.
- Manage service categories, users, requests and reviews through Django Admin.

The database connects users to their profiles, workers to one or more service categories, job requests to clients and workers, and reviews to completed jobs.

## How to open the project on Windows

You need standard Windows Python 3.14 with `pip` and the Python launcher. The Python bundled with MSYS2 UCRT64 does not include `pip` for this setup.

1. Install Python 3.14 from [python.org](https://www.python.org/downloads/). In the installer, enable **pip**, the **Python launcher**, and **Add Python to PATH**.
2. Open the `Django-learning-main` project folder in File Explorer.
3. Click the address bar, type `cmd`, and press Enter. This opens Command Prompt in the project folder.
4. Run these commands:

```bat
py -3.14 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

5. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your web browser.

Keep the Command Prompt window open while using the website. To stop the server, press **Ctrl+C** in that window.

The demo command adds sample service categories and worker profiles so the site has content to browse. The sample worker accounts cannot sign in; create your own account on the website to try the client and worker features.

## Django Admin (optional)

To manage the database in Django Admin, stop the server with **Ctrl+C**, then create an administrator account:

```bat
python manage.py createsuperuser
python manage.py runserver
```

Open [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) and sign in with that account.
