import requests
import json

# 测试API
url = "http://localhost:8000/api/analyze/text"
headers = {
    "Content-Type": "application/json"
}

data = {
    "input_method": "text",
    "text": "这是一个测试。",
    "model_config": {
        "provider": "openai",
        "model_name": "gpt-3.5-turbo",
        "api_key": "test"
    }
}

try:
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")