from django.urls import path
from . import views

app_name = 'djangoapp'
urlpatterns = [
    # Static pages
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    
    # User Management
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_request, name='logout'),
    path('register/', views.registration, name='register'),
    
    # Django Proxy API Services
    path('get_cars/', views.get_cars, name='getcars'),
    path('get_dealers/', views.get_dealers, name='get_dealers'),
    path('get_dealers/<str:state>', views.get_dealers, name='get_dealers_by_state'),
    path('dealer/<int:dealer_id>', views.get_dealer_details, name='dealer_details'),
    path('reviews/dealer/<int:dealer_id>', views.get_dealer_reviews, name='dealer_reviews'),
    path('add_review/', views.add_review, name='add_review'),

    # Frontend Views
    path('', views.index, name='index'),
    path('dealer_page/<int:dealer_id>', views.dealer_details_view, name='dealer_page'),
    path('review_page/<int:dealer_id>', views.add_review_view, name='review_page'),
]

