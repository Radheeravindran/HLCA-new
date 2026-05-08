print("Importing transformers...")
try:
    from transformers import pipeline
    print("Transformers imported.")
    print("Creating pipeline...")
    # Try a simple pipeline (not toxic-bert) to check functionality
    # 'sentiment-analysis' uses distilbert usually
    try:
        classifier = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
        print("Pipeline created successfully.")
    except Exception as e:
        print(f"Pipeline creation failed: {e}")
except Exception as e:
    print(f"Import failed: {e}")

print("Debug transformers complete.")
