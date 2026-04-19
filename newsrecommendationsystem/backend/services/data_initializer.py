import os
import sys
from datetime import datetime, timedelta
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.db.models import get_session, init_db, Article, User, Click, UserIntentGraph
from backend.services.news_scraper import news_scraper
from backend.services.gemini_embeddings import embedding_service
from backend.models.gnn_model import gnn_model

def initialize_database():
    """Initialize database with sample data"""
    print("Initializing database schema...")
    init_db()
    print("✓ Database schema created")
    
    session = get_session()
    
    try:
        if session.query(Article).count() > 0:
            print("Database already has data, skipping initialization")
            return
        
        print("\nCreating sample users...")
        users = []
        for i in range(1, 6):
            user = User(
                username=f"user{i}",
                email=f"user{i}@example.com",
                preferences={
                    'categories': random.sample([
                        'Technology', 'Science', 'Finance', 'Health & Wellness',
                        'Space Exploration', 'Artificial Intelligence', 'Blockchain'
                    ], 3)
                }
            )
            users.append(user)
            session.add(user)
        
        session.commit()
        print(f"✓ Created {len(users)} users")
        
        print("\nGenerating sample articles...")
        sample_articles = news_scraper.generate_sample_articles(count=100)
        
        articles = []
        for idx, article_data in enumerate(sample_articles):
            print(f"Processing article {idx+1}/100...", end='\r')
            
            embedding = embedding_service.encode_single(
                article_data['title'] + " " + article_data['content'][:500]
            )
            
            article = Article(
                title=article_data['title'],
                content=article_data['content'],
                url=article_data['url'],
                source=article_data['source'],
                category=article_data['category'],
                published_at=article_data['published_at'],
                embedding=embedding,
                sentiment=random.uniform(0.3, 0.9)
            )
            articles.append(article)
            session.add(article)
            
            if (idx + 1) % 10 == 0:
                session.commit()
        
        session.commit()
        print(f"\n✓ Created {len(articles)} articles with embeddings")
        
        print("\nGenerating user interactions...")
        for user in users:
            user_articles = random.sample(articles, random.randint(10, 30))
            
            for article in user_articles:
                click = Click(
                    user_id=user.id,
                    article_id=article.id,
                    timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
                    duration=random.uniform(10.0, 300.0),
                    liked=random.choice([True, False, None]),
                    bookmarked=random.choice([True, False])
                )
                session.add(click)
                
                gnn_model.add_node(f"user_{user.id}", "user", [0.0] * 768)
                gnn_model.add_node(f"article_{article.id}", "article", article.embedding or [0.0] * 768)
                gnn_model.add_edge(
                    f"user_{user.id}",
                    f"article_{article.id}",
                    weight=1.5 if click.liked else 0.8
                )
            
            intent_graph = UserIntentGraph(
                user_id=user.id,
                intent="discover_news",
                sentiment="positive",
                topics=user.preferences.get('categories', []),
                stance="neutral",
                entities={"interests": user.preferences.get('categories', [])}
            )
            session.add(intent_graph)
        
        session.commit()
        print(f"✓ Created user interactions and intent graphs")
        
        print("\n✅ Database initialization complete!")
        print(f"   - {len(users)} users")
        print(f"   - {len(articles)} articles")
        print(f"   - GNN graph built with user-article interactions")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    initialize_database()
