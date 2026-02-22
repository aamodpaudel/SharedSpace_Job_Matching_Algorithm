from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    resume_uploaded = models.BooleanField(default=False)
    resume_filename = models.CharField(max_length=255, blank=True)
    resume_url = models.URLField(max_length=500, blank=True)  # Cloudinary URL
    resume_uploaded_at = models.DateTimeField(null=True, blank=True)
    resume_keywords = models.CharField(max_length=500, blank=True, default='software engineer')

    def __str__(self):
        return f"{self.user.email} — {'has resume' if self.resume_uploaded else 'no resume'}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        UserProfile.objects.create(user=instance)
