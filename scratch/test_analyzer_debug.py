import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend'))
import analyzer

engine = analyzer.BullyDetectorEngine()
texts = [
    "You are stupid and I hate you.",
    "Go kill yourself",
    "I will murder you",
    "Normal text here"
]

for t in texts:
    res = engine.analyze_text(t)
    print(f"Text: {t}")
    print(f"Result: {res}")
    print("-" * 20)
