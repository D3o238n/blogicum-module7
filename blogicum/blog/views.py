"""Views for publications, profiles and owner-controlled comments."""

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User

PAGE_SIZE = 10


def post_queryset():
    """Load related objects and count comments in one query."""
    return Post.objects.select_related(
        'author', 'category', 'location').annotate(
        comment_count=Count('comments')).order_by('-pub_date', '-pk')


def published_posts():
    """Return publications currently visible to all readers."""
    return post_queryset().filter(is_published=True,
                                  category__is_published=True,
                                  pub_date__lte=timezone.now())


def paginate(request, posts):
    """Return a page, tolerating invalid or missing page numbers."""
    return Paginator(posts, PAGE_SIZE).get_page(request.GET.get('page'))


def readable_post(request, post_id):
    """Allow authors to preview their own unpublished material."""
    post = get_object_or_404(post_queryset(), pk=post_id)
    if request.user != post.author:
        return get_object_or_404(published_posts(), pk=post_id)
    return post


def index(request):
    """Show a paginated feed of visible posts."""
    return render(request, 'blog/index.html',
                  {'page_obj': paginate(request, published_posts())})


def category_posts(request, category_slug):
    """Show a published category with pagination."""
    category = get_object_or_404(Category, slug=category_slug,
                                 is_published=True)
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': paginate(request,
                             published_posts().filter(category=category)),
    })


def post_detail(request, post_id):
    """Display a readable post, comments and an empty comment form."""
    post = readable_post(request, post_id)
    return render(request, 'blog/detail.html', {
        'post': post, 'form': CommentForm(),
        'comments': post.comments.select_related('author').all(),
    })


def profile(request, username):
    """Show public posts, or all posts to their owner."""
    author = get_object_or_404(User, username=username)
    posts = post_queryset() if request.user == author else published_posts()
    return render(request, 'blog/profile.html', {
        'profile': author,
        'page_obj': paginate(request, posts.filter(author=author)),
    })


@login_required
def edit_profile(request):
    """Update only the authenticated user's profile."""
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    """Create a post and assign ownership on the server."""
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Let the owner edit a post; redirect other users to the post."""
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Show confirmation and delete an owned post only on POST."""
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html',
                  {'form': PostForm(instance=post)})


@login_required
@require_POST
def add_comment(request, post_id):
    """Attach validated comment text to a readable publication."""
    post = readable_post(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/detail.html', {
        'post': post, 'form': form,
        'comments': post.comments.select_related('author').all(),
    })


@login_required
def edit_comment(request, post_id, comment_id):
    """Update a comment only when both parent and owner match."""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id,
                                author=request.user)
    form = CommentForm(request.POST or None, instance=comment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html',
                  {'form': form, 'comment': comment})


@login_required
def delete_comment(request, post_id, comment_id):
    """Confirm and delete an owned comment via POST."""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id,
                                author=request.user)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
