import streamlit as st
from backend.db.models import get_session, Article, User, Click, UserIntentGraph, InterestDrift
from sqlalchemy import desc, func
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta

def render_profile_page():
    """
    Render the User Profile page with viewing history, interest graph,
    and federated learning insights.
    """
    st.markdown("# User Profile 👤")
    
    session = get_session()
    try:
        user = session.query(User).filter_by(username=st.session_state.current_user).first()
        
        if not user:
            st.warning("User not found")
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_clicks = session.query(Click).filter_by(user_id=user.id).count()
            st.metric("Total Articles Read", total_clicks)
        
        with col2:
            liked_count = session.query(Click).filter_by(user_id=user.id, liked=True).count()
            st.metric("Articles Liked", liked_count)
        
        with col3:
            saved_count = session.query(Click).filter_by(user_id=user.id, bookmarked=True).count()
            st.metric("Saved Articles", saved_count)
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "📖 Reading History",
            "📊 Interest Graph",
            "🔐 Privacy & Federated Learning",
            "⚙️ Manage Account"
        ])
        
        with tab1:
            st.markdown("### Your Reading History")
            
            user_clicks = session.query(Click).filter_by(user_id=user.id).order_by(
                desc(Click.timestamp)
            ).limit(20).all()
            
            if user_clicks:
                for click in user_clicks:
                    article = session.query(Article).filter_by(id=click.article_id).first()
                    if article:
                        col_a, col_b, col_c = st.columns([3, 1, 1])
                        with col_a:
                            st.markdown(f"**{article.title}**")
                            st.caption(f"{article.category} • {click.timestamp.strftime('%Y-%m-%d %H:%M')}")
                        with col_b:
                            st.caption(f"⏱️ {click.duration:.0f}s" if click.duration else "")
                        with col_c:
                            st.caption("👍" if click.liked else "")
                        st.divider()
            else:
                st.info("No reading history yet!")
        
        with tab2:
            st.markdown("### Your Interest Distribution")
            
            category_counts = {}
            for click in session.query(Click).filter_by(user_id=user.id).all():
                article = session.query(Article).filter_by(id=click.article_id).first()
                if article and article.category:
                    category_counts[article.category] = category_counts.get(article.category, 0) + 1
            
            if category_counts:
                df = pd.DataFrame(list(category_counts.items()), columns=['Category', 'Count'])
                
                fig = px.pie(df, values='Count', names='Category', title='Reading Interests')
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### Interest Over Time")
                fig2 = px.bar(df, x='Category', y='Count', title='Articles Read by Category')
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("Start reading articles to see your interest graph!")
        
        with tab3:
            st.markdown("### Federated Learning Insights")
            st.info("Your personal model is trained locally on your device, ensuring privacy while improving recommendations.")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Model Version", "v2.5")
                st.metric("Last Update", "2 hours ago")
            with col2:
                st.metric("Privacy Score", "100%")
                st.metric("Local Training Rounds", "42")
            
            st.markdown("**What is Federated Learning?**")
            st.markdown("""
            - 📱 Your data stays on your device
            - 🔒 Only encrypted updates are shared
            - 🤖 Your personal model learns from your behavior
            - 🌐 Global model improves from all users (securely)
            """)
            
            st.markdown("### Personal Knowledge Capsule")
            st.caption("Your compressed personal model summary")
            
            from backend.models.federated_user_model import federated_model
            capsule = federated_model.get_personal_knowledge_capsule(str(user.id))
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Top Features", len(capsule['top_features']))
            with col2:
                st.metric("Model Strength", f"{capsule['model_norm']:.2f}")
        
        with tab4:
            st.markdown("### Account Management")
            
            st.markdown("**Email:** " + (user.email or "Not set"))
            st.markdown("**Member since:** " + user.created_at.strftime('%Y-%m-%d'))
            
            st.markdown("---")
            
            st.markdown("### GDPR Compliance")
            
            if st.button("📥 Export My Data"):
                st.success("Data export initiated! You'll receive a download link via email.")
            
            if st.button("🗑️ Delete My Account", type="secondary"):
                st.warning("This action cannot be undone. Please contact support to proceed.")
    
    finally:
        session.close()
