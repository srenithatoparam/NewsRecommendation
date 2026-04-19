import streamlit as st
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.db.models import get_session, User
from backend.services.click_tracker import track_click

def render_news_card(article, show_score=True, show_explanation=False):
    """
    Render a single news card with modern design.
    """
    score = article.get('fusion_score', article.get('score', 0))
    score_breakdown = article.get('score_breakdown', {})
    
    card_html = f"""
    <div class='news-card'>
        <div class='news-title'>{article.get('title', 'Untitled')}</div>
        <div class='news-meta'>
            <span class='category-tag'>{article.get('category', 'General')}</span>
            {f"<span class='category-tag' style='background: #ed8936;'>{article.get('source', 'Unknown')}</span>" if article.get('source') else ""}
            {f"<span class='score-badge'>Match: {score*100:.0f}%</span>" if show_score and score > 0 else ""}
        </div>
        <div style='color: #4a5568; line-height: 1.6; margin-bottom: 12px;'>
            {article.get('content', '')[:250]}...
        </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
    
    with col1:
        if st.button("👍 Like", key=f"like_{article.get('id')}_{id(article)}", use_container_width=True):
            session = get_session()
            try:
                user = session.query(User).filter_by(username=st.session_state.current_user).first()
                if user:
                    track_click(user.id, article.get('id'), liked=True, duration=60.0)
            finally:
                session.close()
            st.success("Liked!")
    
    with col2:
        if st.button("🔖 Save", key=f"save_{article.get('id')}_{id(article)}", use_container_width=True):
            session = get_session()
            try:
                user = session.query(User).filter_by(username=st.session_state.current_user).first()
                if user:
                    track_click(user.id, article.get('id'), bookmarked=True, duration=30.0)
            finally:
                session.close()
            st.success("Saved!")
    
    with col3:
        if st.button("❓ Why?", key=f"why_{article.get('id')}_{id(article)}", use_container_width=True):
            st.session_state[f"show_explanation_{article.get('id')}"] = True
    
    with col4:
        if article.get('url'):
            st.link_button("📖 Read Full Article", article['url'], use_container_width=True)
    
    if st.session_state.get(f"show_explanation_{article.get('id')}", False):
        with st.expander("🔍 Why this article?", expanded=True):
            if score_breakdown:
                st.markdown("**Score Breakdown:**")
                st.progress(score_breakdown.get('sneg', 0), text=f"Semantic Match: {score_breakdown.get('sneg', 0)*100:.1f}%")
                st.progress(score_breakdown.get('gnn', 0), text=f"Community Score: {score_breakdown.get('gnn', 0)*100:.1f}%")
                st.progress(score_breakdown.get('lrcg', 0), text=f"AI Relevance: {score_breakdown.get('lrcg', 0)*100:.1f}%")
                st.progress(score_breakdown.get('pfue', 0), text=f"Personal Model: {score_breakdown.get('pfue', 0)*100:.1f}%")
                
                st.markdown("**Explanation:**")
                st.info(f"This article scored {score*100:.1f}% overall. " + 
                       (article.get('explanation', 'Recommended based on your reading history and preferences.')))
            else:
                st.info("This article matches your interests based on your reading history and preferences.")
            
            if st.button("Close", key=f"close_exp_{article.get('id')}"):
                st.session_state[f"show_explanation_{article.get('id')}"] = False
                st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)

def render_trending_card(article, rank):
    """
    Render a trending news item in the sidebar.
    """
    st.markdown(f"""
    <div class='trending-item'>
        <div style='font-weight: 600; color: #2d3748; margin-bottom: 4px;'>
            {rank}. {article.get('title', 'Untitled')[:60]}...
        </div>
        <div style='font-size: 0.85em; color: #718096;'>
            {article.get('category', 'General')}
        </div>
    </div>
    """, unsafe_allow_html=True)
