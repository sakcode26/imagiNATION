from django import forms
from .models import Idea, Comment
from django.contrib.auth.models import User
from .models import Profile

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'skills', 'image']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell the Nation about your mission...'}),
            'skills': forms.TextInput(attrs={'placeholder': 'Python, Django, AI, Poetry (separate with spaces or commas)'}),
        }

class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        # Make sure 'cover_image' and 'blueprint_file' are added here
        fields = ['title', 'category', 'content', 'looking_for_collaborators', 'cover_image', 'blueprint_file']

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'placeholder': 'Share your thoughts or offer to collaborate...', 
                'rows': 3, 
                'style': 'width: 100%; border-radius: 12px; border: 1px solid #e2e8f0; padding: 15px; font-family: inherit; resize: none;'
            }),
        }