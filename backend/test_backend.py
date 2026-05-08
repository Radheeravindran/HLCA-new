import requests
import json
import time
import subprocess
import sys

def run_tests():
    print("Starting server...")
    server_process = subprocess.Popen([sys.executable, "app.py"])
    print("Waiting 15 seconds for models to load...")
    time.sleep(15)
    
    try:
        print("Testing /lexicon/add endpoint...")
        res = requests.post("http://127.0.0.1:5000/lexicon/add", json={"word": "testabusiveword", "weight": 0.95})
        print(res.json())
        
        print("\nTesting exact match on newly added word...")
        res2 = requests.post("http://127.0.0.1:5000/analyze", json={"text": "you are a testabusiveword"})
        print(res2.json())
        
        print("\nTesting fuzzy match on misspelled word...")
        res3 = requests.post("http://127.0.0.1:5000/analyze", json={"text": "you are a testabusivword"}) # missing 'e'
        print(res3.json())
        
    finally:
        server_process.terminate()
        server_process.wait()
        print("Server terminated.")

if __name__ == "__main__":
    run_tests()
