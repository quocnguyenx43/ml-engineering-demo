import requests
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

def check_health():
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200, response.status_code
    except requests.exceptions.RequestException:
        return False, None

def predict_http(payload):
    try:
        response = requests.post(f"{API_URL}/predict", json=payload, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}
