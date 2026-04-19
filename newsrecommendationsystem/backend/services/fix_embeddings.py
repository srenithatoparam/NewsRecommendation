import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.db.models import get_session, Article
from backend.services.gemini_embeddings import embedding_service

def regenerate_embeddings():
    """Regenerate embeddings for all articles that have placeholder zeros"""
    session = get_session()
    
    try:
        articles = session.query(Article).all()
        
        print(f"Regenerating embeddings for {len(articles)} articles...")
        
        for idx, article in enumerate(articles, 1):
            if article.embedding and all(x == 0.0 for x in article.embedding):
                print(f"Processing article {idx}/{len(articles)}: {article.title[:50]}...")
                
                text = article.title + " " + article.content[:500]
                embedding = embedding_service.encode_single(text)
                
                article.embedding = embedding
                
                if idx % 10 == 0:
                    session.commit()
                    print(f"  ✓ Committed {idx} articles")
        
        session.commit()
        print(f"\n✅ Successfully regenerated embeddings for {len(articles)} articles")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    regenerate_embeddings()
