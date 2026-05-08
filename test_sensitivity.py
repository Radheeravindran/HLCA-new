import requests
import json

def test_sensitivity():
    url = "http://localhost:5000/analyze"
    test_cases = [
        {"text": "This is a normal webpage with some news.", "expected": False},
        {"text": "I hope you have a great day!", "expected": False},
        {"text": "You are stupid and I hate you.", "expected": True},
        {"text": "This product is bad and expensive.", "expected": False}, # Negative but not bullying (tricky for VADER)
    ]
    
    print("\n--- Sensitivity Test ---")
    for case in test_cases:
        try:
            response = requests.post(url, json={"text": case["text"]})
            data = response.json()
            is_bully = data['is_bullying']
            score = data['confidence']
            
            result = "PASS" if is_bully == case["expected"] else "FAIL"
            print(f"Text: '{case['text'][:30]}...' | Score: {score:.2f} | Bully: {is_bully} | [{result}]")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_sensitivity()
