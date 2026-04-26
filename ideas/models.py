import os

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from PIL import Image # Make sure Pillow is installed
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(default='default.jpg', upload_to='profile_pics')
    bio = models.TextField(max_length=500, blank=True)
    skills = models.CharField(max_length=255, help_text="e.g. Python, NLP, Creative Writing", blank=True)
    following = models.ManyToManyField('self', related_name='followers', symmetrical=False, blank=True)

    def __str__(self):
            return f"{self.user.username}'s Profile"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs) # Save the original first

        img = Image.open(self.image.path)

        # If the image is too large or not square, we resize it to 300x300
        if img.height > 300 or img.width > 300:
            output_size = (300, 300)
            img.thumbnail(output_size)
            img.save(self.image.path)


# Intermediary model for Follower logic
class Contact(models.Model):
    user_from = models.ForeignKey(Profile, related_name='rel_from_set', on_delete=models.CASCADE)
    user_to = models.ForeignKey(Profile, related_name='rel_to_set', on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

# Signals to automatically create a profile when a new user signs up
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

class Idea(models.Model):
    CATEGORY_CHOICES = [
        ('TECH', 'Technology/Coding'),
        ('ART', 'Visual Arts'),
        ('LIT', 'Literature/Writing'),
        ('SOC', 'Social Impact'),
    ]

    code_archive = models.FileField(upload_to='code_archives/', blank=True, null=True)
    image = models.ImageField(upload_to='idea_pics/', blank=True, null=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=4, choices=CATEGORY_CHOICES, default='TECH')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    looking_for_collaborators = models.BooleanField(default=False)
    title = models.CharField(max_length=200)
    
    # New Fields
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    blueprint_file = models.FileField(upload_to='blueprints/', blank=True, null=True)


    def __str__(self):
        return self.title
    
class ProjectFile(models.Model):
    # This links the file to a specific Idea
    idea = models.ForeignKey(Idea, related_name='files', on_delete=models.CASCADE)
    file = models.FileField(upload_to='project_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def filename(self):
        return os.path.basename(self.file.name)
    
class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    idea = models.ForeignKey(Idea, related_name="likes", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'idea') # Prevents double-liking

class Comment(models.Model):
    idea = models.ForeignKey(Idea, related_name="comments", on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)