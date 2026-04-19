from backend.services.realtime_news_fetcher import realtime_news_fetcher
from backend.services.gemini_embeddings import embedding_service
from backend.db.models import get_session, Article
from datetime import datetime, timedelta
import json

class NewsUpdateService:
    """
    Service to automatically fetch and update news articles.
    Fetches real-time news from NewsAPI and stores in database.
    """
    
    def __init__(self):
        self.news_fetcher = realtime_news_fetcher
        self.embedding_service = embedding_service
    
    def fetch_and_store_latest_news(self, articles_per_category=5):
        """Fetch latest news and store in database with embeddings"""
        print("Fetching latest news from NewsAPI...")
        
        articles = self.news_fetcher.fetch_diverse_news(articles_per_category=articles_per_category)
        
        if not articles:
            print("No articles fetched from NewsAPI")
            return 0
        
        session = get_session()
        stored_count = 0
        
        try:
            for article_data in articles:
                existing = session.query(Article).filter_by(url=article_data['url']).first()
                if existing:
                    continue
                
                embedding_text = f"{article_data['title']} {article_data['content']}"
                try:
                    embedding = self.embedding_service.encode_single(embedding_text)
                except Exception as e:
                    print(f"Embedding error for article: {e}")
                    embedding = []
                
                article = Article(
                    title=article_data['title'],
                    content=article_data['content'],
                    url=article_data['url'],
                    source=article_data['source'],
                    category=article_data['category'],
                    published_at=article_data['published_at'],
                    embedding=embedding,
                    entities={'author': article_data.get('author', 'Unknown')},
                    topics=[article_data['category']],
                    sentiment=0.5
                )
                
                session.add(article)
                stored_count += 1
            
            session.commit()
            print(f"Successfully stored {stored_count} new articles")
            return stored_count
            
        except Exception as e:
            session.rollback()
            print(f"Error storing articles: {e}")
            return 0
        finally:
            session.close()
    
    def get_recent_articles(self, hours=24, limit=100):
        """Get recent articles from database"""
        session = get_session()
        
        try:
            cutoff_time = datetime.utcnow() - timedelta(hours=hours)
            articles = session.query(Article).filter(
                Article.created_at >= cutoff_time
            ).order_by(Article.published_at.desc()).limit(limit).all()
            
            return articles
        finally:
            session.close()
    
    def clean_old_articles(self, days=30):
        """Remove articles older than specified days"""
        session = get_session()
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            deleted = session.query(Article).filter(
                Article.created_at < cutoff_date
            ).delete()
            
            session.commit()
            print(f"Cleaned {deleted} old articles")
            return deleted
            
        except Exception as e:
            session.rollback()
            print(f"Error cleaning old articles: {e}")
            return 0
        finally:
            session.close()
    
    def refresh_news_if_needed(self, max_age_hours=6):
        """Refresh news if latest articles are older than max_age_hours"""
        session = get_session()
        
        try:
            latest_article = session.query(Article).order_by(
                Article.created_at.desc()
            ).first()
            
            if not latest_article:
                print("No articles found, fetching initial news...")
                return self.fetch_and_store_latest_news(articles_per_category=10)
            
            age = datetime.utcnow() - latest_article.created_at
            age_hours = age.total_seconds() / 3600
            
            if age_hours >= max_age_hours:
                print(f"Latest article is {age_hours:.1f} hours old, fetching new news...")
                return self.fetch_and_store_latest_news(articles_per_category=7)
            else:
                print(f"News is fresh ({age_hours:.1f} hours old), skipping fetch")
                return 0
                
        finally:
            session.close()

news_update_service = NewsUpdateService()
