import streamlit as st
from backend.db.models import get_session, Article, User, Click
from frontend.components.news_cards import render_news_card
from sqlalchemy import desc

def render_saved_page():
    """
    Render the Saved Articles page.
    """
    st.markdown("# Saved Articles 🔖")
    st.markdown("Your bookmarked articles for later reading")
    
    session = get_session()
    try:
        user = session.query(User).filter_by(username=st.session_state.current_user).first()
        
        if not user:
            st.warning("User not found")
            return
        
        saved_clicks = session.query(Click).filter_by(
            user_id=user.id,
            bookmarked=True
        ).order_by(desc(Click.timestamp)).all()
        
        if saved_clicks:
            st.info(f"You have {len(saved_clicks)} saved articles")
            
            for click in saved_clicks:
                article = session.query(Article).filter_by(id=click.article_id).first()
                if article:
                    render_news_card({
                        'id': article.id,
                        'title': article.title,
                        'content': article.content,
                        'url': article.url,
                        'source': article.source,
                        'category': article.category
                    }, show_score=False)
        else:
            st.info("No saved articles yet. Bookmark articles to read them later!")
            
            st.markdown("### Suggested Articles to Save")
            suggested = session.query(Article).order_by(desc(Article.published_at)).limit(5).all()
            
            for article in suggested:
                render_news_card({
                    'id': article.id,
                    'title': article.title,
                    'content': article.content,
                    'url': article.url,
                    'source': article.source,
                    'category': article.category
                }, show_score=False)
    
    finally:
        session.close()
