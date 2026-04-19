import trafilatura
import requests
from typing import List, Dict
from datetime import datetime
import random

class NewsScraper:
    """
    News scraper using Trafilatura for content extraction.
    Simulates real-time news ingestion from multiple sources.
    """
    
    def __init__(self):
        self.sources = {
            'technology': [
                'https://techcrunch.com',
                'https://www.theverge.com',
                'https://arstechnica.com'
            ],
            'science': [
                'https://www.sciencedaily.com',
                'https://phys.org'
            ],
            'business': [
                'https://www.bloomberg.com',
                'https://www.reuters.com/business'
            ]
        }
    
    def scrape_url(self, url: str) -> Dict:
        """
        Scrape a single URL and extract article content.
        """
        try:
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                return None
            
            text = trafilatura.extract(downloaded)
            metadata = trafilatura.extract_metadata(downloaded)
            
            if not text:
                return None
            
            article = {
                'url': url,
                'title': metadata.title if metadata and metadata.title else "Untitled",
                'content': text,
                'source': metadata.sitename if metadata and metadata.sitename else url,
                'published_at': datetime.utcnow(),
                'category': self._infer_category(url)
            }
            
            return article
            
        except Exception as e:
            print(f"Scraping error for {url}: {e}")
            return None
    
    def _infer_category(self, url: str) -> str:
        """Infer category from URL"""
        url_lower = url.lower()
        
        if any(tech in url_lower for tech in ['tech', 'gadget', 'software', 'ai', 'crypto']):
            return 'Technology'
        elif any(sci in url_lower for sci in ['science', 'research', 'space', 'physics']):
            return 'Science'
        elif any(biz in url_lower for biz in ['business', 'finance', 'economy', 'market']):
            return 'Finance'
        elif any(pol in url_lower for pol in ['politics', 'government', 'election']):
            return 'Global Politics'
        else:
            return 'General'
    
    def generate_sample_articles(self, count: int = 50) -> List[Dict]:
        """
        Generate sample news articles for testing.
        In production, this would scrape real news sources.
        """
        categories = [
            'Technology', 'Science', 'Finance', 'Health & Wellness',
            'Entertainment', 'Sports', 'Global Politics', 'Environment',
            'Artificial Intelligence', 'Blockchain', 'Space Exploration',
            'Quantum Computing', 'Sustainable Living', 'Fitness'
        ]
        
        tech_titles = [
            ("SpaceX unveils new reusable lunar lander", "Next-gen spacecraft promises affordable deep-space travel with advanced reusability features..."),
            ("AI breakthrough in protein folding prediction", "New neural network achieves unprecedented accuracy in predicting complex protein structures..."),
            ("Quantum computer solves optimization problem", "Latest quantum processor demonstrates quantum advantage in real-world applications..."),
            ("Tech stocks rebound with strong earnings", "Experts predict continued growth with sustained ad revenue and cloud expansion..."),
            ("New study shows benefits of mindfulness", "Research indicates regular meditation improves cognitive function and reduces stress..."),
            ("Blockchain adoption grows in supply chain", "Major corporations integrate distributed ledger technology for transparency..."),
            ("Renewable energy reaches new milestone", "Solar and wind power generation surpasses fossil fuels in several regions..."),
            ("VR headset ships with advanced features", "Next-generation device offers higher resolution and improved comfort for extended use..."),
            ("Robotics company unveils humanoid assistant", "AI-powered robot demonstrates natural movement and conversational abilities..."),
            ("Electric vehicle sales surge globally", "Consumer demand drives record adoption of sustainable transportation..."),
        ]
        
        articles = []
        
        for i in range(count):
            category = random.choice(categories)
            title, content_snippet = random.choice(tech_titles)
            
            title = f"{title} - {category} Update #{i+1}"
            content = content_snippet + " " * 100 + f"Full article content for {title}. " * 20
            
            article = {
                'title': title,
                'content': content,
                'url': f"https://news-source.com/article/{i+1}",
                'source': random.choice(['TechNews', 'ScienceDaily', 'FinanceHub', 'HealthToday']),
                'category': category,
                'published_at': datetime.utcnow()
            }
            
            articles.append(article)
        
        return articles

news_scraper = NewsScraper()
