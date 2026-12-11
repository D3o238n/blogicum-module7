"""Forms with explicit editable field lists."""

from django import forms
from .models import Comment, Post, User


class PostForm(forms.ModelForm):
    """Create and edit publications without exposing ownership."""

    class Meta:
        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image')
        widgets = {'pub_date': forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'})}


class CommentForm(forms.ModelForm):
    """Edit comment text only."""

    class Meta:
        model = Comment
        fields = ('text',)


class ProfileForm(forms.ModelForm):
    """Edit the current user's public account details."""

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')
