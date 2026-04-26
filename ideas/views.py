from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.urls import reverse_lazy
from django.views import generic
from .forms import IdeaForm, CommentForm, UserUpdateForm, ProfileUpdateForm
from .models import Idea, Like, Profile, Contact  

# --- 1. HOME FEED ---
def home_feed(request):
    category_filter = request.GET.get('category')
    if category_filter:
        all_ideas = Idea.objects.filter(category=category_filter).order_by('-created_at')
    else:
        all_ideas = Idea.objects.all().order_by('-created_at')
    
    return render(request, 'ideas/feed.html', {
        'ideas': all_ideas,
        'current_category': category_filter
    })

# --- 2. IDEA DETAIL & COMMENTS ---
def idea_detail(request, pk):
    idea = get_object_or_404(Idea, pk=pk)
    comments = idea.comments.all().order_by('-created_at')
    
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to comment.")
            return redirect('login')
            
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.idea = idea
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment posted!")
            return redirect('idea_detail', pk=idea.pk)
    else:
        form = CommentForm()

    return render(request, 'ideas/idea_detail.html', {
        'idea': idea,
        'comments': comments,
        'form': form,
    })

# --- 3. CREATE IDEA ---
@login_required
def create_idea(request):
    if request.method == 'POST':
        # request.FILES is critical for your project images/zips
        form = IdeaForm(request.POST, request.FILES) 
        if form.is_valid():
            idea = form.save(commit=False)
            idea.author = request.user
            idea.save()
            messages.success(request, "Your idea has been shared with the Nation!")
            return redirect('home')
    else:
        form = IdeaForm()
    
    return render(request, 'ideas/post_idea.html', {'form': form})

# --- 4. USER PROFILE (STUDIO) ---
def profile(request, username):
    user_profile = get_object_or_404(User, username=username)
    user_ideas = Idea.objects.filter(author=user_profile).order_by('-created_at')
    
    return render(request, 'ideas/profile.html', {
        'user_profile': user_profile, 
        'user_ideas': user_ideas
    })

# --- 5. LIKES ---
@login_required
def like_idea(request, pk):
    idea = get_object_or_404(Idea, pk=pk)
    like_qs = Like.objects.filter(user=request.user, idea=idea)
    
    if like_qs.exists():
        like_qs.delete()
    else:
        Like.objects.create(user=request.user, idea=idea)
    
    return redirect(request.META.get('HTTP_REFERER', 'home'))

# --- 6. AUTHENTICATION ---
class SignUpView(generic.CreateView):
    form_class = UserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f"Welcome to the Nation, {self.object.username}!")
        return response
    
@login_required
def edit_idea(request, pk):
    idea = get_object_or_404(Idea, pk=pk, author=request.user) # Ensures only the author can edit
    if request.method == 'POST':
        # instance=idea is the magic part that tells Django to UPDATE instead of CREATE
        form = IdeaForm(request.POST, request.FILES, instance=idea) 
        if form.is_valid():
            form.save()
            messages.success(request, "Blueprint updated successfully!")
            return redirect('idea_detail', pk=idea.pk)
    else:
        form = IdeaForm(instance=idea)
    
    return render(request, 'ideas/post_idea.html', {
        'form': form,
        'edit_mode': True  # Use this to change the title to "Edit Blueprint" in HTML
    })
@login_required
def delete_idea(request, pk):
    idea = get_object_or_404(Idea, pk=pk, author=request.user)
    if request.method == 'POST':
        idea.delete()
        messages.success(request, "Blueprint successfully wiped from the Nation's records.")
        return redirect('home')
    
    # If they just visit the link, show a confirmation page
    return render(request, 'ideas/delete_confirm.html', {'idea': idea})

@login_required
def follow_user(request, username):
    target_user = get_object_or_404(User, username=username)
    if request.user != target_user:
        target_profile = target_user.profile
        my_profile = request.user.profile
        
        if my_profile.following.filter(id=target_profile.id).exists():
            my_profile.following.remove(target_profile)
        else:
            my_profile.following.add(target_profile)
            
    return redirect('profile', username=username)

@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        # request.FILES is mandatory for images!
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('profile', username=request.user.username)
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    return render(request, 'ideas/edit_profile.html', {'u_form': u_form, 'p_form': p_form})