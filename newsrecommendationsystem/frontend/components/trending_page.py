import streamlit as st
from backend.db.models import get_session, Article
from frontend.components.news_cards import render_news_card
from sqlalchemy import desc, func

def render_trending_page():
    """
    Render the Trending News page with latest and popular articles.
    """
    st.markdown("# Trending News 🔥")
    st.markdown("Discover what's making headlines right now")
    
    session = get_session()
    try:
        tab1, tab2, tab3 = st.tabs(["🔥 Hot Now", "📈 Rising", "🌍 Global"])
        
        with tab1:
            st.markdown("### Top Trending Articles")
            trending_articles = session.query(Article).order_by(desc(Article.published_at)).limit(15).all()
            
            for article in trending_articles:
                render_news_card({
                    'id': article.id,
                    'title': article.title,
                    'content': article.content,
                    'url': article.url,
                    'source': article.source,
                    'category': article.category,
                    'score': 0.85
                }, show_score=False)
        
        with tab2:
            st.markdown("### Rising Stories")
            rising_articles = session.query(Article).order_by(func.random()).limit(10).all()
            
            for article in rising_articles:
                render_news_card({
                    'id': article.id,
                    'title': article.title,
                    'content': article.content,
                    'url': article.url,
                    'source': article.source,
                    'category': article.category
                }, show_score=False)
        
        with tab3:
            st.markdown("### Global Headlines")
            global_articles = session.query(Article).filter(
                Article.category.in_(['Global Politics', 'Environment', 'Science'])
            ).order_by(desc(Article.published_at)).limit(10).all()
            
            for article in global_articles:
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
