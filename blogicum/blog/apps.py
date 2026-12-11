"""Blog application configuration."""
from django.apps import AppConfig


class BlogConfig(AppConfig):
    """Provide the Russian application title."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'
    verbose_name = 'Блог'
