from datetime import datetime
from backend.db.models import get_session, Click, TransparencyLedger, Article
from backend.models.gnn_model import gnn_model
from backend.models.federated_user_model import federated_model

def track_click(user_id: int, article_id: int, liked: bool = None, bookmarked: bool = False, duration: float = None):
    """
    Track user interaction with an article.
    Updates database, GNN graph, and trains federated model.
    """
    session = get_session()
    
    try:
        existing_click = session.query(Click).filter_by(
            user_id=user_id,
            article_id=article_id
        ).first()
        
        if existing_click:
            if liked is not None:
                existing_click.liked = liked
            if bookmarked:
                existing_click.bookmarked = bookmarked
            if duration:
                existing_click.duration = duration
            existing_click.timestamp = datetime.utcnow()
        else:
            new_click = Click(
                user_id=user_id,
                article_id=article_id,
                timestamp=datetime.utcnow(),
                duration=duration,
                liked=liked,
                bookmarked=bookmarked
            )
            session.add(new_click)
        
        session.commit()
        
        if liked is not None:
            gnn_model.update_from_click(str(user_id), article_id, liked)
            
            article = session.query(Article).filter_by(id=article_id).first()
            if article and article.embedding:
                interaction = {
                    'embedding': article.embedding,
                    'liked': liked or bookmarked,
                    'article_id': article_id
                }
                gradient_update = federated_model.local_train(
                    user_id=str(user_id),
                    user_interactions=[interaction],
                    learning_rate=0.01
                )
                
                print(f"Federated model updated for user {user_id}")
        
        return True
        
    except Exception as e:
        print(f"Error tracking click: {e}")
        session.rollback()
        return False
    finally:
        session.close()

def log_recommendation(
    user_id: int,
    article_id: int,
    recommendation_score: float,
    semantic_score: float,
    gnn_score: float,
    llm_score: float,
    federated_score: float,
    explanation: str
):
    """
    Log recommendation decision to transparency ledger.
    """
    session = get_session()
    
    try:
        ledger_entry = TransparencyLedger(
            user_id=user_id,
            article_id=article_id,
            recommendation_score=recommendation_score,
            semantic_score=semantic_score,
            gnn_score=gnn_score,
            llm_score=llm_score,
            federated_score=federated_score,
            explanation=explanation,
            timestamp=datetime.utcnow()
        )
        
        session.add(ledger_entry)
        session.commit()
        
        return True
        
    except Exception as e:
        print(f"Error logging recommendation: {e}")
        session.rollback()
        return False
    finally:
        session.close()
