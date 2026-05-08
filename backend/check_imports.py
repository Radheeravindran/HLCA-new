import sys
print("Starting import check...")
try:
    import torch
    print(f"Torch imported: {torch.__version__}")
except Exception as e:
    print(f"Torch failed: {e}")

try:
    import transformers
    from transformers import pipeline
    print(f"Transformers imported: {transformers.__version__}")
except Exception as e:
    print(f"Transformers failed: {e}")

try:
    import nltk
    print(f"NLTK imported: {nltk.__version__}")
    nltk.download('wordnet')
    print("NLTK download success")
except Exception as e:
    print(f"NLTK failed: {e}")

try:
    print("Attempting to load BERT model...")
    pipe = pipeline("text-classification", model="unitary/toxic-bert", top_k=None)
    print("BERT Model loaded successfully!")
except Exception as e:
    print(f"BERT Load Failed: {e}")

print("Import check complete.")
