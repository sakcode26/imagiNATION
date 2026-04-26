from django.urls import path
from . import views
from .views import SignUpView # Add this to imports


urlpatterns = [
    path('', views.home_feed, name='home'),
    path('post/', views.create_idea, name='post_idea'),
    path('idea/<int:pk>/', views.idea_detail, name='idea_detail'), # New dynamic path
    path('signup/', SignUpView.as_view(), name='signup'),
    path('', views.home_feed, name='home'),
    path('like/<int:pk>/', views.like_idea, name='like_idea'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('idea/new/', views.create_idea, name='create_idea'),  # Use create_idea
    path('idea/<int:pk>/edit/', views.edit_idea, name='edit_idea'), # Add this
    path('idea/<int:pk>/delete/', views.delete_idea, name='delete_idea'),
]