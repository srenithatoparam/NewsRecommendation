import os
import requests
from typing import List, Dict
from datetime import datetime, timedelta
import hashlib

class RealtimeNewsFetcher:
    """
    Real-time news fetcher using NewsAPI.
    Fetches breaking news and top headlines from worldwide sources.
    """
    
    def __init__(self):
        self.api_key = os.getenv('NEWSAPI_KEY')
        self.base_url = 'https://newsapi.org/v2'
        self.categories = ['technology', 'science', 'business', 'health', 'sports', 'entertainment', 'general']
        
    def fetch_top_headlines(self, category=None, country='us', page_size=20):
        """Fetch top headlines from NewsAPI"""
        if not self.api_key:
            print("Warning: NEWSAPI_KEY not set, returning empty list")
            return []
            
        endpoint = f'{self.base_url}/top-headlines'
        params = {
            'apiKey': self.api_key,
            'pageSize': page_size,
            'language': 'en'
        }
        
        if category:
            params['category'] = category
        else:
            params['country'] = country
            
        try:
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'ok':
                return self._process_articles(data.get('articles', []))
            else:
                print(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
                
        except Exception as e:
            print(f"Error fetching news: {e}")
            return []
    
    def fetch_everything(self, query=None, from_date=None, page_size=20):
        """Fetch news articles using the everything endpoint"""
        if not self.api_key:
            print("Warning: NEWSAPI_KEY not set, returning empty list")
            return []
            
        endpoint = f'{self.base_url}/everything'
        
        if not from_date:
            from_date = (datetime.utcnow() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        params = {
            'apiKey': self.api_key,
            'pageSize': page_size,
            'language': 'en',
            'sortBy': 'publishedAt',
            'from': from_date
        }
        
        if query:
            params['q'] = query
        else:
            params['q'] = 'technology OR science OR business OR health'
            
        try:
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'ok':
                return self._process_articles(data.get('articles', []))
            else:
                print(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
                
        except Exception as e:
            print(f"Error fetching news: {e}")
            return []
    
    def fetch_diverse_news(self, articles_per_category=10):
        """Fetch diverse news across all categories"""
        all_articles = []
        
        for category in self.categories:
            articles = self.fetch_top_headlines(category=category, page_size=articles_per_category)
            all_articles.extend(articles)
        
        return all_articles
    
    def _process_articles(self, articles: List[Dict]) -> List[Dict]:
        """Process and normalize NewsAPI articles"""
        processed = []
        
        for article in articles:
            if not article.get('title') or article['title'] == '[Removed]':
                continue
                
            content = article.get('description', '') or article.get('content', '') or ''
            if not content or content == '[Removed]':
                continue
            
            processed_article = {
                'title': article.get('title', 'Untitled'),
                'content': content[:2000],
                'url': article.get('url', ''),
                'source': article.get('source', {}).get('name', 'Unknown'),
                'category': self._infer_category(article),
                'published_at': self._parse_date(article.get('publishedAt')),
                'image_url': article.get('urlToImage'),
                'author': article.get('author', 'Unknown')
            }
            
            processed.append(processed_article)
        
        return processed
    
    def _parse_date(self, date_str):
        """Parse NewsAPI date string"""
        if not date_str:
            return datetime.utcnow()
        try:
            return datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%SZ')
        except:
            return datetime.utcnow()
    
    def _infer_category(self, article: Dict) -> str:
        """Infer category from article content"""
        title = (article.get('title', '') + ' ' + article.get('description', '')).lower()
        
        category_keywords = {
            'Technology': ['tech', 'ai', 'software', 'computer', 'app', 'digital', 'crypto', 'blockchain'],
            'Science': ['science', 'research', 'study', 'discovery', 'space', 'nasa', 'physics'],
            'Business': ['business', 'market', 'stock', 'economy', 'finance', 'company', 'ceo'],
            'Health': ['health', 'medical', 'doctor', 'disease', 'treatment', 'vaccine'],
            'Sports': ['sport', 'game', 'player', 'team', 'match', 'championship', 'soccer', 'basketball'],
            'Entertainment': ['movie', 'music', 'celebrity', 'film', 'actor', 'entertainment'],
            'Politics': ['politic', 'government', 'president', 'election', 'senate', 'congress'],
            'Environment': ['climate', 'environment', 'green', 'renewable', 'pollution', 'sustainability']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in title for keyword in keywords):
                return category
        
        return 'General'

realtime_news_fetcher = RealtimeNewsFetcher()
