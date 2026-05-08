import torch
import re
import os
import nltk
import difflib
from transformers import pipeline
# Using vader for sentiment as a backup or auxiliary, but HLCA emphasizes Custom Lexicon
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import random
import numpy as np

# Download necessary NLTK data
def download_nltk_data():
    resources = ['wordnet', 'omw-1.4', 'punkt', 'stopwords', 'punkt_tab']
    for r in resources:
        try:
            nltk.data.find(f'corpora/{r}')
        except LookupError:
            try:
                nltk.data.find(f'tokenizers/{r}')
            except LookupError:
                try:
                    nltk.download(r)
                except:
                    print(f"Failed to download {r}")

download_nltk_data()

from nltk.stem import WordNetLemmatizer
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

class BullyDetectorEngine:
    def __init__(self):
        print("Initializing HLCA Engine...")
        
        # 1. Lexicon Module Setup
        print("Step 1: Loading Lexicon tools...")
        self.lemmatizer = WordNetLemmatizer()
        try:
            self.stop_words = set(stopwords.words('english'))
        except:
            print("Downloading stopwords...")
            nltk.download('stopwords')
            self.stop_words = set(stopwords.words('english'))
            
        self.bad_words = self._load_bad_words()
        
        # 2. CyberBERT Module Setup
        print("Step 2: Loading CyberBERT (Disabled for Environment Compatibility)...")
        self.bert_available = False
        self.bert_classifier = None
        print("Running in Lexicon-Only mode.")

        # 3. Sentiment Analysis Setup
        print("Step 3: Initializing Sentiment Analyzer...")
        self.sentiment_analyzer = SentimentIntensityAnalyzer()

        # 4. Trained ML Model Setup (NEW)
        self.trained_model_path = os.path.join(os.path.dirname(__file__), "trained_model.joblib")
        self.trained_model = None
        if os.path.exists(self.trained_model_path):
            print(f"Step 4: Loading custom trained model from {self.trained_model_path}...")
            try:
                import joblib
                self.trained_model = joblib.load(self.trained_model_path)
                print("Custom trained model loaded successfully.")
            except Exception as e:
                print(f"Failed to load trained model: {e}")
        else:
            print("Step 4: No custom trained model found. Skipping.")

        # 5. Fusion Weights (HCS)
        self.alpha_default = 0.3 
        
        # Homoglyph Map (Expanded for better adversarial defense)
        self.homoglyph_map = {
            '@': 'a', '4': 'a', '8': 'b', '(': 'c', '{': 'c', '[': 'c', '3': 'e', 
            '6': 'g', '9': 'g', '#': 'h', '!': 'i', '1': 'i', '|': 'i', '0': 'o', 
            '5': 's', '$': 's', '+': 't', '7': 't', 'v': 'u', 'w': 'vv', 'x': 'ks', 'z': 's'
        }
        print("HLCA Engine Initialized.")

    def _load_bad_words(self):
        try:
            base_dir = os.path.dirname(__file__)
            file_path = os.path.join(base_dir, 'abusive_words.txt')
            bad_words = {}
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.strip().lower().split(',')
                        word = parts[0].strip()
                        if word:
                            # If weight is provided in file "word,weight", use it. Else default 1.0
                            weight = 1.0
                            if len(parts) > 1:
                                try:
                                    weight = float(parts[1])
                                except:
                                    pass
                            bad_words[word] = weight
            print(f"Loaded {len(bad_words)} entries from lexicon.")
            return bad_words
        except Exception as e:
            print(f"Error loading bad words: {e}")
            return {}

    def reload_lexicon(self):
        print("Reloading lexicon...")
        self.bad_words = self._load_bad_words()

    def _preprocess(self, text):
        # 1. Lowercase
        text = text.lower()
        
        # 2. Homoglyph Normalization
        # Replace characters based on map
        norm_text_chars = []
        for char in text:
            norm_text_chars.append(self.homoglyph_map.get(char, char))
        norm_text = "".join(norm_text_chars)
        
        # 3. Tokenization
        try:
            tokens = word_tokenize(norm_text)
        except LookupError:
            nltk.download('punkt')
            nltk.download('punkt_tab')
            tokens = word_tokenize(norm_text)
            
        # 4. Stop-word and punctuation removal (Keep valid words)
        # HLCA: "Tokenization and lowercasing Stop-word and punctuation removal"
        clean_tokens = [t for t in tokens if t.isalnum() and t not in self.stop_words]
        
        # 5. Lemmatization
        # "X' = Lemma(Norm(T))"
        lemmatized_tokens = [self.lemmatizer.lemmatize(t) for t in clean_tokens]
        
        # Reconstruct string for BERT (Space separated lemmatized tokens)
        processed_text = " ".join(lemmatized_tokens)
        
        return processed_text, lemmatized_tokens

    def _calculate_lis(self, tokens):
        # LIS = (1/N) * Sum(si * fi)
        # fi = frequency of abusive token wi
        # si = severity weight
        # N = total detected abusive terms (sum of frequencies, i.e., total count of abusive tokens found)
        
        total_severity = 0.0
        abusive_count = 0
        detected_keywords = {} # word -> count
        
        for token in tokens:
            if token in self.bad_words:
                severity = self.bad_words[token]
                total_severity += severity
                abusive_count += 1
                detected_keywords[token] = detected_keywords.get(token, 0) + 1
            else:
                # FR-3.2: Fuzzy matching for adversarial defense (Lowered cutoff for better sensitivity)
                matches = difflib.get_close_matches(token, self.bad_words.keys(), n=1, cutoff=0.75)
                if matches:
                    matched_word = matches[0]
                    severity = self.bad_words[matched_word]
                    total_severity += severity
                    abusive_count += 1
                    detected_keywords[matched_word] = detected_keywords.get(matched_word, 0) + 1
        
        if abusive_count == 0:
            return 0.0, {}
            
        # Refined LIS Formula: Accounts for the density of abusive terms.
        # Adjusted for large documents: If 10% or more tokens are abusive, it's a high score.
        # But we ensure it's not overly diluted by large amounts of safe text.
        density_factor = max(1, len(tokens) * 0.10)
        lis_score = min(1.0, total_severity / density_factor)
        
        # Boost LIS if there are multiple unique bad words
        if len(detected_keywords) > 2:
            lis_score = min(1.0, lis_score * 1.5)
        
        return lis_score, detected_keywords

    def analyze_text(self, raw_text):
        if not raw_text:
            return {
                'is_bullying': False, 
                'confidence': 0.0, 
                'components': {},
                'method': 'HLCA'
            }
            
        # Step 1: Preprocessing
        # Note: BERT might perform better on raw sentences, but HLCA insists on using the preprocessed output X'
        # We will use the preprocessed text for both LIS and BERT to be strict to algorithm.
        processed_text, tokens = self._preprocess(raw_text)
        
        if not processed_text and not tokens:
             return {'is_bullying': False, 'confidence': 0.0, 'method': 'HLCA'}

        # Step 2: Lexicon Analysis (LIS)
        lis_score, detected_keywords = self._calculate_lis(tokens)
        
        # Lexical Decision Ld (Threshold usually 0.5)
        # We don't stop here, we fuse.
        
        # Step 3: CyberBERT Contextual Classification (CAS)
        cas_score = 0.0
        if self.bert_available:
            try:
                # Truncate to 512 tokens for BERT
                # Use raw_text for BERT if processed text is too stripped?
                # Use raw_text for BERT because pre-trained transformers rely on full sentence context
                results = self.bert_classifier(raw_text[:2000]) # approximate char limit
                if isinstance(results, list) and isinstance(results[0], list):
                    results = results[0]
                elif isinstance(results, list):
                    pass # Keep results as is
                else:
                    results = [results]
                    
                # Interpret results
                # library 'unitary/toxic-bert' outputs labels like 'toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate'
                # or just 'toxic' with score.
                # If using 'distilbert...sst-2', labels are NEGATIVE/POSITIVE.
                
                max_score = 0.0
                
                # Check model type by inspecting labels
                labels = [r['label'] for r in results]
                
                is_sst2 = 'NEGATIVE' in labels
                
                if is_sst2:
                    # SST-2: Negative is bad
                    for res in results:
                        if res['label'] == 'NEGATIVE':
                            max_score = res['score']
                else:
                    # Toxic BERT (multi-label)
                    # We take the max score among toxic categories
                     for res in results:
                         label = res['label'].lower()
                         if label != 'neutral' and label != 'non-toxic': # explicit check
                             if res['score'] > max_score:
                                 max_score = res['score']
                
                cas_score = max_score
                
            except Exception as e:
                print(f"BERT Inference Error: {e}")
                cas_score = 0.0
        
        # Step 3: Sentiment Analysis (SAS)
        # Using VADER to detect negative sentiment/aggression (FR-4)
        sentiment_res = self.sentiment_analyzer.polarity_scores(raw_text)
        # Compound score ranges from -1 to 1. We normalize negative scores to 0-1.
        sas_score = max(0, -sentiment_res['compound'])

        # Step 4: Trained ML Prediction (TML)
        tml_score = 0.0
        if self.trained_model:
            try:
                # model is a pipeline, so we can pass raw text or list of texts
                # [0] for the first (and only) sample, [1] for the probability of class 1 (OFF)
                probs = self.trained_model.predict_proba([raw_text])[0]
                tml_score = float(probs[1]) 
            except Exception as e:
                print(f"TML Inference Error: {e}")
                tml_score = 0.0

        # Step 5: Hybrid Fusion (HCS)
        # Updated formula for TRAINED mode:
        # HCS = (0.2 * LIS) + (0.2 * SAS) + (0.6 * TML)
        # We prioritize the trained model (TML) as it's been tuned on your dataset.
        
        if self.trained_model:
            hcs_score = (0.2 * lis_score) + (0.2 * sas_score) + (0.6 * tml_score)
            method_desc = "HLCA (Trained ML Hybrid)"
        elif self.bert_available:
            hcs_score = (0.3 * lis_score) + (0.5 * cas_score) + (0.2 * sas_score)
            method_desc = "HLCA (Hybrid Lexicon-CyberBERT-Sentiment)"
        else:
            hcs_score = (0.6 * lis_score) + (0.4 * sas_score)
            method_desc = "HLCA (Hybrid Lexicon-Sentiment)"
        
        # Step 6: Final Decision & Severity Mapping
        threshold_critical = 0.85
        threshold_high = 0.65
        threshold_moderate = 0.40
        threshold_mild = 0.15
        
        if hcs_score >= threshold_critical:
            label = 'Critical'
            is_abusive = True
        elif hcs_score >= threshold_high:
            label = 'High'
            is_abusive = True
        elif hcs_score >= threshold_moderate:
            label = 'Moderate'
            is_abusive = True
        elif hcs_score >= threshold_mild:
            label = 'Mild'
            is_abusive = True
        else:
            label = 'Safe'
            is_abusive = False
            
        # Hard constraint: If explicit abusive keywords are found, elevate to at least Mild
        if len(detected_keywords) > 0 and not is_abusive:
            label = 'Mild'
            is_abusive = True
            hcs_score = max(hcs_score, float(threshold_mild))
        
        return {
            'is_bullying': is_abusive,
            'confidence': float(hcs_score),
            'label': label,
            'components': {
                'lexicon_lis': float(lis_score),
                'bert_cas': float(cas_score),
                'sentiment_sas': float(sas_score),
                'tml_trained_score': float(tml_score),
                'keywords': list(detected_keywords.keys())
            },
            'method': method_desc
        }
