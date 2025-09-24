from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
from models import Article
from datetime import datetime
import feedparser

# HuggingFace pipelines
from transformers import pipeline

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ Initialize HuggingFace pipelines once
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")

CATEGORIES = ["Politics", "Sports", "Technology", "Health", "Business"]

def summarize_text(text: str) -> str:
    if not text:
        return ""
    try:
        input_len = len(text.split())
        max_len = min(80, max(20, input_len // 2 + 20))
        min_len = min(30, max(5, input_len // 3))
        summary = summarizer(
            text,
            max_length=max_len,
            min_length=min_len,
            do_sample=False
        )[0]["summary_text"]
        return summary
    except Exception as e:
        print("Summarization error:", e)
        return text

def categorize_text(text: str, fallback: str) -> str:
    try:
        result = classifier(text, candidate_labels=CATEGORIES)
        best_category = result["labels"][0]
        if result["scores"][0] < 0.5:
            return fallback
        return best_category
    except Exception as e:
        print("Categorization error:", e)
        return fallback

def analyze_sentiment(text: str) -> str:
    """Return sentiment label (Positive / Neutral / Negative)"""
    try:
        result = sentiment_analyzer(text[:512])[0]
        label = result["label"].capitalize()
        return label
    except Exception as e:
        print("Sentiment error:", e)
        return "Neutral"

@app.get("/articles")
def get_articles(
    db: Session = Depends(get_db),
    category: str = Query(None),
    sentiment: str = Query(None),
    keyword: str = Query(None)
):
    query = db.query(Article)

    if category:
        query = query.filter(Article.category == category)
    if sentiment:
        query = query.filter(Article.sentiment == sentiment)
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            (Article.title.ilike(like_pattern)) |
            (Article.summary.ilike(like_pattern))
        )

    articles = query.order_by(Article.published.desc()).all()
    return articles

@app.post("/fetch-articles")
def fetch_articles(db: Session = Depends(get_db)):
    # Clear old articles
    db.query(Article).delete()

    feeds = {
        "Technology": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
        "Health": "https://rss.nytimes.com/services/xml/rss/nyt/Health.xml",
        "Business": "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml",
        "Sports": "https://rss.nytimes.com/services/xml/rss/nyt/Sports.xml",
        "Politics": "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml"
    }

    for rss_category, rss_url in feeds.items():
        feed = feedparser.parse(rss_url)
        for entry in feed.entries[:5]:
            raw_summary = getattr(entry, "summary", entry.title)
            summarized = summarize_text(raw_summary)
            category = categorize_text(entry.title + " " + summarized, fallback=rss_category)
            sentiment = analyze_sentiment(summarized)

            article = Article(
                title=entry.title,
                summary=summarized,
                category=category,
                sentiment=sentiment,
                link=entry.link,
                published=datetime.utcnow()
            )
            db.add(article)

    db.commit()
    return {"message": "Articles fetched, summarized, categorized & sentiment analyzed successfully"}
