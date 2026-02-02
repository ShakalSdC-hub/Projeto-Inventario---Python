import requests

API_URL = "http://localhost:8000"

def get_institutions():
    try:
        response = requests.get(f"{API_URL}/institutions/")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def create_institution(data):
    try:
        response = requests.post(f"{API_URL}/institutions/", json=data)
        return response
    except Exception as e:
        return None

def get_credit_lines():
    try:
        response = requests.get(f"{API_URL}/credit-lines/")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def create_credit_line(data):
    try:
        response = requests.post(f"{API_URL}/credit-lines/", json=data)
        return response
    except:
        return None

def calculate_opportunity_cost(data):
    try:
        response = requests.post(f"{API_URL}/simulator/opportunity-cost", json=data)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None
