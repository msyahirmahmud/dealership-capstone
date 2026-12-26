import requests
import os
from urllib.parse import quote

# backend urls, fallback to local if not in docker
backend_url = os.getenv('backend_url', default="http://localhost:3030")
sentiment_analyzer_url = os.getenv('sentiment_analyzer_url', default="http://localhost:5000/")

# Seconds to wait for a service, so a stuck one can't hang the site
TIMEOUT = 10

def get_request(endpoint, **kwargs):
    params_str = ""
    if kwargs:
        for k, v in kwargs.items():
            params_str += k + "=" + str(v) + "&"
            
    req_url = backend_url + endpoint + "?" + params_str
    print(f"Executing GET request to {req_url}")
    
    try:
        res = requests.get(req_url, timeout=TIMEOUT)
        # print("got response:", res.json())
        return res.json()
    except Exception as e:
        print(f"Network error: {e}")
        return None

def analyze_review_sentiments(text_input):
    target_url = sentiment_analyzer_url + "analyze/" + quote(text_input, safe='')
    try:
        resp = requests.get(target_url, timeout=TIMEOUT)
        return resp.json()
    except Exception as e:
        print(f"Error calling sentiment analyzer: {e}")
        return {"sentiment": "neutral"} # default to neutral if fails

def post_review(payload):
    target_url = backend_url + "/insertReview"
    try:
        res = requests.post(target_url, json=payload, timeout=TIMEOUT)
        # print(res.json())
        return res.json()
    except Exception as e:
        print(f"Failed to post review: {e}")
        return None
