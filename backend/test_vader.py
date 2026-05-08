from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()
texts = [
    "I will end you and your family",
    "You are a failure",
    "I hate you so much",
    "Have a nice day"
]

for t in texts:
    vs = analyzer.polarity_scores(t)
    print(f"Text: {t}")
    print(f"  Score: {vs}")
    print("-" * 20)
