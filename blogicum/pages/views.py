"""Static class-based pages and friendly error responses."""
from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Display information about the project."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Display community rules."""

    template_name = 'pages/rules.html'


def page_not_found(request, exception):
    """Render the custom missing page response."""
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    """Render a generic server error without exposing internals."""
    return render(request, 'pages/500.html', status=500)


def csrf_failure(request, reason=''):
    """Render the custom CSRF failure response."""
    return render(request, 'pages/403csrf.html', status=403)
