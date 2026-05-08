import requests
import json
import base64

def test_api():
    url = "http://localhost:5000/analyze"
    payload = {
        "text": "You are stupid and I hate you.",
        "url": "http://test.com",
        "screenshot": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
        "timestamp": 1234567890
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print("Response JSON:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print(f"Test Failed: {e}")

if __name__ == "__main__":
    test_api()
