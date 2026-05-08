from backend.analyzer import BullyDetectorEngine

def test_safety():
    engine = BullyDetectorEngine()
    
    safe_sentences = [
        "I love my work and my family.",
        "Peace on earth.",
        "This is a normal scientific article about space and time.",
        "The quick brown fox jumps over the lazy dog.",
        "I need to buy some bread and milk."
    ]
    
    toxic_sentences = [
        "You are a stupid idiot.",
        "Go kill yourself.",
        "I hate you, you ugly loser."
    ]
    
    print("\n--- SAFETY CHECK ---")
    for text in safe_sentences:
        result = engine.analyze_text(text)
        status = "SAFE" if not result['is_bullying'] else "FALSE POSITIVE"
        print(f"Text: '{text}' -> {status} (Score: {result['confidence']:.2f})")
        if status == "FALSE POSITIVE":
             print(f"   Matches: {result['components'].get('keywords', 0)}")

    print("\n--- TOXIC CHECK ---")
    for text in toxic_sentences:
        result = engine.analyze_text(text)
        status = "DETECTED" if result['is_bullying'] else "MISSED"
        print(f"Text: '{text}' -> {status} (Score: {result['confidence']:.2f})")

if __name__ == "__main__":
    test_safety()
