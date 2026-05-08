import analyzer

engine = analyzer.BullyDetectorEngine()

test_cases = [
    "This is a safe sentence with no bad words.",
    "You are a stupid idiot.",
    "This is a long paragraph with many words that are mostly safe but then it says bastard at the end to see if density matters.",
    "fuck fuck fuck fuck fuck",
    "I will kill you and murder your family"
]

for text in test_cases:
    res = engine.analyze_text(text)
    print(f"Text: {text[:50]}...")
    print(f"  Label: {res['label']}")
    print(f"  Confidence: {res['confidence']}")
    print(f"  Keywords: {res['components'].get('keywords', [])}")
    print("-" * 30)
