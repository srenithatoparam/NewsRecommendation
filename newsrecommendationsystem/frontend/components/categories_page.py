import streamlit as st
from backend.db.models import get_session, Article, User
from frontend.components.news_cards import render_news_card
from sqlalchemy import func, desc

def render_categories_page():
    """
    Render the Categories customization page matching the mockup design.
    """
    st.markdown("# Customize Your Feed")
    st.markdown("Select the topics you're passionate about")
    
    session = get_session()
    try:
        user = session.query(User).filter_by(username=st.session_state.current_user).first()
        
        if not user:
            st.warning("User not found")
            return
        
        current_prefs = user.preferences or {}
        selected_categories = current_prefs.get('categories', [])
        
        all_categories = [
            'Technology', 'Fircinan', 'Finance', 'Space Intelligence',
            'Technchain', 'Health & Wellness', 'Artificial Intelligence',
            'Space Exploration', 'Finance', 'Global Politics',
            'Sustainable Living', 'Quatium Computing', 'Global Politics',
            'Sustainable Living', 'Science', 'Entertainment', 'Esports'
        ]
        
        st.markdown("### Featured Article")
        featured_article = session.query(Article).order_by(func.random()).first()
        if featured_article:
            render_news_card({
                'id': featured_article.id,
                'title': featured_article.title,
                'content': featured_article.content,
                'url': featured_article.url,
                'source': featured_article.source,
                'category': featured_article.category
            }, show_score=False)
        
        st.markdown("### Select Your Interests")
        
        cols = st.columns(3)
        new_selected = []
        
        for idx, category in enumerate(all_categories):
            with cols[idx % 3]:
                if st.checkbox(
                    category,
                    value=category in selected_categories,
                    key=f"cat_check_{category}"
                ):
                    new_selected.append(category)
        
        if st.button("💾 Save Preferences", type="primary"):
            user.preferences = {'categories': new_selected}
            session.commit()
            st.success("Preferences saved successfully!")
            st.balloons()
        
        st.markdown("---")
        st.markdown("### Discover More")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("📱 **Explore Local News**")
            st.caption("Stay updated with news from your area")
        
        with col2:
            st.markdown("🌐 **Explore Local Plews**")
            st.caption("Discover trending stories nearby")
        
    finally:
        session.close()
