from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
import json
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_http_methods, require_POST
from .models import CarMake, CarModel
from .restapis import get_request, analyze_review_sentiments, post_review

# Create your views here.
def about_view(request):
    return render(request, 'djangoapp/about.html')

def contact_view(request):
    return render(request, 'djangoapp/contact.html')

@require_http_methods(['GET', 'POST'])
def login_user(request):
    if request.method == 'GET':
        return render(request, 'djangoapp/login.html')
        
    # parse the JSON payload for POST
    req_data = json.loads(request.body)
    usr = req_data['userName']
    pwd = req_data['password']
    
    # try authenticating
    user_obj = authenticate(username=usr, password=pwd)
    resp = {"userName": usr}
    
    if user_obj is not None:
        login(request, user_obj)
        resp["status"] = "Authenticated"
    return JsonResponse(resp)

@require_POST
def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})

@require_http_methods(['GET', 'POST'])
def registration(request):
    if request.method == 'GET':
        return render(request, 'djangoapp/register.html')
        
    payload = json.loads(request.body)
    usr = payload['userName']
    pwd = payload['password']
    f_name = payload['firstName']
    l_name = payload['lastName']
    mail = payload['email']
    
    exists = False
    
    try:
        # Check if user already exists
        User.objects.get(username=usr)
        exists = True
    except:
        print("Looks like a new user!")
        
    if not exists:
        # create_user() does not run AUTH_PASSWORD_VALIDATORS by itself
        try:
            validate_password(pwd, User(username=usr, first_name=f_name, last_name=l_name, email=mail))
        except ValidationError as error:
            return JsonResponse({"userName": usr, "error": " ".join(error.messages)})
        new_usr = User.objects.create_user(
            username=usr,
            first_name=f_name,
            last_name=l_name,
            password=pwd,
            email=mail
        )
        login(request, new_usr)
        return JsonResponse({"userName": usr, "status": "Authenticated"})
    else:
        return JsonResponse({"userName": usr, "error": "Already Registered"})

def get_cars(request):
    # check if we need to seed the cars db
    num_makes = CarMake.objects.filter().count()
    if num_makes == 0:
        # print("seeding data...")
        audi = CarMake.objects.create(name='Audi', description='Great German cars')
        CarModel.objects.create(name='A6', type='SEDAN', year=2023, car_make=audi)
        
    all_models = CarModel.objects.select_related('car_make')
    car_list = []
    for m in all_models:
        car_list.append({'CarMake': m.car_make.name, 'CarModel': m.name})
    return JsonResponse({'CarModels': car_list})

# -----------------
# Proxy Services
# -----------------
def get_dealers(request, state="All"):
    api_url = "/fetchDealers"
    dealers_data = get_request(api_url)
    
    if dealers_data and state != "All":
        # filter the data locally based on state
        dealers_data = [dealer for dealer in dealers_data if dealer.get('state') == state]
        
    return JsonResponse({"status": 200, "dealers": dealers_data if dealers_data else []})

def get_dealer_details(request, dealer_id):
    if dealer_id:
        url = "/fetchDealer/" + str(dealer_id)
        dealer_obj = get_request(url)
        return JsonResponse({"status": 200, "dealer": dealer_obj})
    else:
        return JsonResponse({"status": 400, "message": "Bad Request"})

def get_dealer_reviews(request, dealer_id):
    if dealer_id:
        endpoint = "/fetchReview/dealer/" + str(dealer_id)
        reviews_list = get_request(endpoint)
        if reviews_list:
            for rev in reviews_list:
                # get the sentiment from microservice
                try:
                    sentiment_response = analyze_review_sentiments(rev['review'])
                    rev['sentiment'] = sentiment_response['sentiment'] if sentiment_response else "neutral"
                except:
                    # fallback just in case
                    rev['sentiment'] = "neutral"
        return JsonResponse({"status": 200, "reviews": reviews_list if reviews_list else []})
    else:
        return JsonResponse({"status": 400, "message": "Bad Request"})

@require_POST
def add_review(request):
    if not request.user.is_anonymous:
        parsed_data = json.loads(request.body)
        # The author is whoever is logged in, not whatever name the browser sends
        parsed_data['name'] = request.user.username
        try:
            post_review(parsed_data)
            return JsonResponse({"status": 200})
        except:
            return JsonResponse({"status": 401, "message": "Error posting review"})
    else:
        return JsonResponse({"status": 403, "message": "Unauthorized"})

# Frontend templates rendering
def index(request):
    return render(request, 'djangoapp/index.html')

def dealer_details_view(request, dealer_id):
    return render(request, 'djangoapp/dealer_details.html')

def add_review_view(request, dealer_id):
    return render(request, 'djangoapp/add_review.html')
