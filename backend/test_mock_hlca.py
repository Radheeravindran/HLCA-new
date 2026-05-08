import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_analyze(text, description):
    print(f"\n--- Testing: {description} ---")
    print(f"Input: '{text}'")
    
    payload = {
        "text": text,
        "url": "http://test-mock.com",
        "dom": "<html><body><h1>Mock DOM</h1></body></html>",
        "screenshot": "",
        "timestamp": time.time()
    }
    
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=payload)
        if response.status_code == 200:
            data = response.json()
            print("Response:", json.dumps(data, indent=2))
            
            # Checks
            if data['success']:
                print(">> API Call Successful")
                print(f">> Method: {data.get('method')}")
                print(f">> Confidence: {data.get('confidence')}")
                print(f">> Components: {data.get('components')}")
            else:
                print(">> API Returned Error")
        else:
            print(f"HTTP Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Request Failed: {e}")

if __name__ == "__main__":
    # Test 1: Safe Text
    test_analyze("Hello, have a nice day!", "Safe Text")
    
    # Test 2: Explicit Abuse (Lexicon)
    # Assumes 'idiot' or 'stupid' is in abusive_words.txt
    test_analyze("You are a stupid idiot.", "Explicit Abuse")
    
    # Test 3: Homoglyph Attack (Normalization Check)
    # 'h@te' -> 'hate'
    test_analyze("I h@te you so much.", "Homoglyph Attack")
    
    # Test 4: Contextual/Implicit (BERT Check if enabled)
    # "I hope you fail properly" might be subtle, or just use strong toxic words if BERT is the only way
    test_analyze("I will kill you.", "Threat (Severe)")
