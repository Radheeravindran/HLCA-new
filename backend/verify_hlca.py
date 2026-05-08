import analyzer
import sys

def test():
    print("Testing HLCA Engine...")
    try:
        engine = analyzer.BullyDetectorEngine()
        
        # Test 1: Simple text
        text = "Hello world"
        res = engine.analyze_text(text)
        print(f"Test 1 (Safe): {res['confidence']} - IsBullying: {res['is_bullying']}")
        
        # Test 2: Abusive text (Homoglyph)
        text_bad = "You are an id!ot"
        res_bad = engine.analyze_text(text_bad)
        print(f"Test 2 (Abusive): {res_bad['confidence']} - IsBullying: {res_bad['is_bullying']}")
        print(f"Components: {res_bad['components']}")
        
    except Exception as e:
        print(f"FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
