from datetime import datetime, timedelta
from collections import defaultdict
from backend.db.models import get_session, Click, Article, InterestDrift
import math

def calculate_interest_drift(user_id: int):
    """
    Calculate and store interest drift metrics for a user.
    Tracks how user interests change over time by week.
    """
    session = get_session()
    
    try:
        current_week = math.floor(datetime.utcnow().timestamp() / (7 * 24 * 3600))
        
        recent_clicks = session.query(Click).filter_by(user_id=user_id).filter(
            Click.timestamp >= datetime.utcnow() - timedelta(days=7)
        ).all()
        
        category_counts = defaultdict(int)
        total_clicks = 0
        
        for click in recent_clicks:
            article = session.query(Article).filter_by(id=click.article_id).first()
            if article and article.category:
                weight = 1.5 if click.liked else 1.0
                category_counts[article.category] += weight
                total_clicks += 1
        
        if total_clicks == 0:
            return
        
        for category, count in category_counts.items():
            interest_score = count / max(total_clicks, 1)
            
            existing_drift = session.query(InterestDrift).filter_by(
                user_id=user_id,
                category=category,
                week_number=current_week
            ).first()
            
            if existing_drift:
                existing_drift.interest_score = interest_score
                existing_drift.timestamp = datetime.utcnow()
            else:
                new_drift = InterestDrift(
                    user_id=user_id,
                    category=category,
                    interest_score=interest_score,
                    timestamp=datetime.utcnow(),
                    week_number=current_week
                )
                session.add(new_drift)
        
        session.commit()
        
    except Exception as e:
        print(f"Error calculating interest drift: {e}")
        session.rollback()
    finally:
        session.close()

def get_interest_drift_history(user_id: int, weeks: int = 4):
    """
    Get interest drift history for visualization.
    """
    session = get_session()
    
    try:
        drifts = session.query(InterestDrift).filter_by(user_id=user_id).order_by(
            InterestDrift.week_number.desc()
        ).limit(weeks * 10).all()
        
        return [{
            'category': d.category,
            'score': d.interest_score,
            'week': d.week_number,
            'timestamp': d.timestamp
        } for d in drifts]
        
    finally:
        session.close()
