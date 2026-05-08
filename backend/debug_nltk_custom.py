import nltk
from nltk.stem import WordNetLemmatizer
from nltk.corpus import stopwords
import traceback

print("Starting Debug")
try:
    print("Checking wordnet...")
    nltk.long_message = True
    try:
        nltk.data.find('corpora/wordnet')
        print("Wordnet found.")
    except LookupError:
        print("Wordnet NOT found. Downloading...")
        nltk.download('wordnet')

    print("Checking omw-1.4...")
    try:
        nltk.data.find('corpora/omw-1.4')
    except:
        nltk.download('omw-1.4')

    print("Instantiating Lemmatizer...")
    lemmatizer = WordNetLemmatizer()
    print("Lemmatizer instantiated.")
    print("Lemmatizing 'running' ->", lemmatizer.lemmatize('running'))
    
    print("Checking stopwords...")
    try:
        sw = stopwords.words('english')
        print(f"Stopwords loaded. Count: {len(sw)}")
    except LookupError:
        print("Stopwords NOT found. Downloading...")
        nltk.download('stopwords')
        sw = stopwords.words('english')
        print("Stopwords loaded.")

except Exception:
    traceback.print_exc()

print("Debug Complete")
