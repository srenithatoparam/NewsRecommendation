import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.db.models import init_db, get_session, User, Article, Click
from datetime import datetime, timedelta
import json

print("Initializing database schema...")
init_db()
print("Database schema created successfully!")

session = get_session()

existing_users = session.query(User).count()
if existing_users == 0:
    print("Adding sample users...")
    users = [
        User(
            username='user1',
            email='user1@example.com',
            preferences={'categories': ['Technology', 'Science', 'Business']},
            federated_model={},
            embedding=[]
        ),
        User(
            username='user2',
            email='user2@example.com',
            preferences={'categories': ['Sports', 'Entertainment', 'Politics']},
            federated_model={},
            embedding=[]
        ),
        User(
            username='admin',
            email='admin@example.com',
            preferences={'categories': ['All']},
            federated_model={},
            embedding=[]
        )
    ]
    session.add_all(users)
    session.commit()
    print(f"Added {len(users)} users")

existing_articles = session.query(Article).count()
if existing_articles == 0:
    print("Adding sample articles...")
    articles = [
        Article(
            title="Breakthrough in Quantum Computing Achieved",
            content="Researchers have made significant progress in quantum computing, potentially revolutionizing the field of computational science.",
            url="https://example.com/quantum-computing",
            source="Tech News",
            category="Technology",
            published_at=datetime.utcnow() - timedelta(hours=2),
            embedding=[],
            entities={"organizations": ["MIT"], "locations": ["Cambridge"]},
            topics=["quantum computing", "technology", "research"],
            sentiment=0.8
        ),
        Article(
            title="Global Climate Summit Concludes with New Agreements",
            content="World leaders have reached new agreements on climate action during this year's global summit.",
            url="https://example.com/climate-summit",
            source="World News",
            category="Politics",
            published_at=datetime.utcnow() - timedelta(hours=5),
            embedding=[],
            entities={"organizations": ["UN"], "locations": ["Geneva"]},
            topics=["climate", "politics", "environment"],
            sentiment=0.6
        ),
        Article(
            title="AI Revolutionizes Healthcare Diagnostics",
            content="Artificial intelligence is transforming the way doctors diagnose diseases, improving accuracy and speed.",
            url="https://example.com/ai-healthcare",
            source="Health Tech",
            category="Science",
            published_at=datetime.utcnow() - timedelta(hours=8),
            embedding=[],
            entities={"organizations": ["WHO"], "technologies": ["AI"]},
            topics=["artificial intelligence", "healthcare", "medicine"],
            sentiment=0.9
        ),
        Article(
            title="Stock Markets Reach New Heights",
            content="Major stock indices hit record highs as investor confidence grows amid economic recovery.",
            url="https://example.com/stock-markets",
            source="Financial Times",
            category="Business",
            published_at=datetime.utcnow() - timedelta(hours=12),
            embedding=[],
            entities={"organizations": ["NYSE", "NASDAQ"]},
            topics=["finance", "stock market", "economy"],
            sentiment=0.7
        ),
        Article(
            title="Championship Team Wins Historic Victory",
            content="The local team secured a historic championship victory in an exciting finale.",
            url="https://example.com/championship",
            source="Sports Daily",
            category="Sports",
            published_at=datetime.utcnow() - timedelta(hours=1),
            embedding=[],
            entities={"organizations": ["NBA"], "locations": ["Los Angeles"]},
            topics=["sports", "basketball", "championship"],
            sentiment=0.95
        ),
        Article(
            title="New Streaming Service Launches with Original Content",
            content="A new streaming platform debuts with exclusive original programming and competitive pricing.",
            url="https://example.com/streaming-service",
            source="Entertainment Weekly",
            category="Entertainment",
            published_at=datetime.utcnow() - timedelta(hours=3),
            embedding=[],
            entities={"organizations": ["Netflix competitors"]},
            topics=["entertainment", "streaming", "media"],
            sentiment=0.65
        )
    ]
    session.add_all(articles)
    session.commit()
    print(f"Added {len(articles)} articles")

print("Database initialization complete!")
session.close()
