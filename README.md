# SharedSpace - Summer Internship Finder & Matching Algorithm Project

**SharedSpace** is a NLP based full-stack, AI-driven SaaS internship matching algorithm project designed to seamlessly help and track internship appications for a student. Moving beyond endless scrolling and generic applications, SharedSpace leverages advanced algorithms to match students with highly relevant internship roles based on their unique profiles, resumes, and extracted keywords.

This repository contains the complete system architecture, including the backend engine, user authentication flows, resume processing, and API integrations necessary to power the matching algorithm.

---

## Core Features

- **Algorithmic Internship Matching**: Integrates with the **Adzuna Job API** to fetch and filter live internship listings tailored to the user's extracted skills and resume keywords.
- **Intelligent Resume Processing**: Users can upload their resumes (stored securely in **Cloudinary**), which are parsed to extract key professional terms (e.g., "software engineer", "data scientist").
- **Seamless Authentication**: Powered by **Django Allauth**, supporting robust, passwordless Magic Link logins and Google OAuth for frictionless onboarding.
- **Robust Full-Stack Architecture**: Built on **Django 6.0.2**, ensuring enterprise-grade security, scalability, and rapid feature iteration.
- **Automated Deployment Ready**: Pre-configured for seamless deployment on **Render** using Gunicorn, WhiteNoise for static file serving, and PostgreSQL.

---

## Technical Stack & Architecture

SharedSpace operates as a modern, monolithic web application optimized for deployment as a SaaS product.

### Backend Engine & Framework
- **Framework**: Django 6.0.2 (Python)
- **Database**: SQLite (Local Dev) / PostgreSQL (Neon DB for Production)
- **ORM**: Django ORM with automatic signal-based profile creation

### Authentication & User Management
- **Library**: `django-allauth`
- **Supported Methods**: Email/Magic Link (Passwordless) and Google OAuth
- **Profile Data**: Extends base user models to track resume upload status, Cloudinary URLs, and parsed keywords (`UserProfile` model).

### External APIs & Third-Party Integrations
- **Job Data Engine**: **Adzuna Job API** (provides real-time job listings matched against user keywords).
- **Media & File Storage**: **Cloudinary** (persistent, cloud-based storage for user resumes and media via `cloudinary_storage`).

### Frontend & UI
- **Templating**: Django Templates (`core_app`, `account`)
- **Styling**: Vanilla CSS (extracted and minified via custom build scripts)
- **Assets**: Managed by Django `staticfiles` and compressed via `whitenoise.middleware.WhiteNoiseMiddleware` in production.

### Deployment & DevOps
- **Hosting**: Render (`render.yaml` provided)
- **Server**: Gunicorn (`sharedspace_backend.wsgi`)
- **Static Files**: WhiteNoise

---

## Local Development Setup

Follow these steps to run the SharedSpace matching algorithm locally.

### 1. Clone the Repository
```bash
git clone https://github.com/aamodpaudel/SharedSpace_Job_Matching_Algorithm.git
cd SharedSpace_Job_Matching_Algorithm
```

### 2. Environment Configuration
Create a `.env` file in the root directory and configure the following variables:

```env
# Django Core
DJANGO_SECRET_KEY=your_secure_random_key
DEBUG=True

# Database (Optional for local, defaults to SQLite)
# DATABASE_URL=postgres://user:password@host:port/database

# Authentication (Google OAuth)
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret

# Adzuna Job API
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=us

# Cloudinary Storage
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret
```

### 3. Install Dependencies
Ensure you have Python 3.10+ installed.

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Database Migrations
Apply the initial schema:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Run the Server
```bash
python manage.py runserver
```
Navigate to `http://localhost:8000` to view the application.

---

## Production Deployment (Render)

The platform is designed to be easily deployed to Render as a Web Service.

1. Connect your GitHub repository to Render.
2. Render will automatically detect the `render.yaml` configuration.
3. Configure your Environment Variables in the Render Dashboard (specifically `DJANGO_SECRET_KEY`, Database credentials, Adzuna, and Cloudinary keys).
4. Render handles the build process: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`.

---

## Security Practices Built-in

- **HTTPS Forced**: `SECURE_SSL_REDIRECT` enabled in production.
- **Secure Cookies**: Session and CSRF cookies restricted to HTTPS.
- **Environment Variables**: Total separation of secrets from the codebase using `python-dotenv`.
- **HSTS Preloading**: Browser-level enforcement for HTTPS connections.

---
*SharedSpace Internship Matching Algorithm — Engineered for Students.*
