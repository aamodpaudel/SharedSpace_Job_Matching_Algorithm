import os
import django
from django.contrib.auth import get_user_model

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sharedspace_backend.settings')
django.setup()

User = get_user_model()

def create_admin():
    username = input("Enter admin username (e.g., admin): ")
    email = input("Enter admin email: ")
    password = input("Enter admin password: ")

    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f"Superuser '{username}' created successfully!")
    else:
        print(f"User '{username}' already exists.")

if __name__ == '__main__':
    create_admin()
