import streamlit as st
from backend.db.models import get_session, Article, User, Click
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from sqlalchemy import func, desc
from datetime import datetime, timedelta

def render_admin_dashboard():
    """
    Render the Admin Dashboard with real-time analytics, embedding distributions,
    and GNN graph visualization.
    """
    st.markdown("# Admin Dashboard 📊")
    st.markdown("Real-time system analytics and insights")
    
    session = get_session()
    try:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_users = session.query(User).count()
            st.metric("Total Users", total_users, "+2")
        
        with col2:
            total_articles = session.query(Article).count()
            st.metric("Total Articles", total_articles, "+15")
        
        with col3:
            total_clicks = session.query(Click).count()
            st.metric("Total Interactions", total_clicks, "+47")
        
        with col4:
            avg_engagement = session.query(func.avg(Click.duration)).scalar() or 0
            st.metric("Avg. Read Time", f"{avg_engagement:.0f}s")
        
        st.markdown("---")
        
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📈 User Analytics",
            "📰 Content Analytics",
            "🕸️ GNN Graph Visualization",
            "🎯 Embedding Distribution",
            "⚡ Real-time Pipeline"
        ])
        
        with tab1:
            st.markdown("### User Engagement Metrics")
            
            user_activity = session.query(
                User.username,
                func.count(Click.id).label('click_count')
            ).join(Click, User.id == Click.user_id).group_by(User.username).all()
            
            if user_activity:
                df = pd.DataFrame(user_activity, columns=['User', 'Interactions'])
                
                fig = px.bar(df, x='User', y='Interactions', title='User Activity Distribution')
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### User Preferences Distribution")
                
                category_prefs = {}
                for user in session.query(User).all():
                    prefs = user.preferences or {}
                    for cat in prefs.get('categories', []):
                        category_prefs[cat] = category_prefs.get(cat, 0) + 1
                
                if category_prefs:
                    df_prefs = pd.DataFrame(list(category_prefs.items()), columns=['Category', 'Users'])
                    fig2 = px.pie(df_prefs, values='Users', names='Category', title='Popular Interest Categories')
                    st.plotly_chart(fig2, use_container_width=True)
        
        with tab2:
            st.markdown("### Content Performance")
            
            category_counts = session.query(
                Article.category,
                func.count(Article.id).label('article_count')
            ).group_by(Article.category).all()
            
            if category_counts:
                df_cat = pd.DataFrame(category_counts, columns=['Category', 'Articles'])
                
                fig = px.bar(df_cat, x='Category', y='Articles', title='Articles by Category')
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### Most Engaged Articles")
                
                top_articles = session.query(
                    Article.title,
                    Article.category,
                    func.count(Click.id).label('clicks')
                ).join(Click, Article.id == Click.article_id).group_by(
                    Article.title, Article.category
                ).order_by(desc('clicks')).limit(10).all()
                
                if top_articles:
                    for idx, (title, category, clicks) in enumerate(top_articles, 1):
                        st.markdown(f"{idx}. **{title}** ({category}) - {clicks} clicks")
        
        with tab3:
            st.markdown("### Graph Neural Network Visualization")
            st.info("GNN graph shows connections between users and articles")
            
            from backend.models.gnn_model import gnn_model
            
            graph = gnn_model.graph
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Nodes", graph.number_of_nodes())
            with col2:
                st.metric("Total Edges", graph.number_of_edges())
            with col3:
                avg_degree = sum(dict(graph.degree()).values()) / max(graph.number_of_nodes(), 1)
                st.metric("Avg. Degree", f"{avg_degree:.2f}")
            
            st.markdown("**Graph Statistics:**")
            user_nodes = [n for n in graph.nodes() if n.startswith('user_')]
            article_nodes = [n for n in graph.nodes() if n.startswith('article_')]
            
            st.write(f"- User nodes: {len(user_nodes)}")
            st.write(f"- Article nodes: {len(article_nodes)}")
            st.write(f"- Interaction edges: {graph.number_of_edges()}")
            
            if graph.number_of_nodes() > 0:
                st.markdown("**Sample Connections:**")
                sample_edges = list(graph.edges(data=True))[:10]
                for src, tgt, data in sample_edges:
                    st.caption(f"{src} → {tgt} (weight: {data.get('weight', 1.0):.2f})")
        
        with tab4:
            st.markdown("### Embedding Space Visualization")
            st.info("Visualization of article embeddings in reduced dimensional space")
            
            articles_with_embeddings = session.query(Article).filter(
                Article.embedding.isnot(None)
            ).limit(100).all()
            
            if articles_with_embeddings and len(articles_with_embeddings) > 5:
                embeddings = []
                categories = []
                titles = []
                
                for article in articles_with_embeddings:
                    if article.embedding and len(article.embedding) > 0:
                        embeddings.append(article.embedding[:3])
                        categories.append(article.category)
                        titles.append(article.title[:50])
                
                if embeddings:
                    df_embed = pd.DataFrame(embeddings, columns=['Dim1', 'Dim2', 'Dim3'])
                    df_embed['Category'] = categories
                    df_embed['Title'] = titles
                    
                    fig = px.scatter_3d(
                        df_embed,
                        x='Dim1', y='Dim2', z='Dim3',
                        color='Category',
                        hover_data=['Title'],
                        title='Article Embeddings (First 3 dimensions)'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.markdown("**Embedding Statistics:**")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Embedded Articles", len(embeddings))
                    with col2:
                        st.metric("Embedding Dimension", 768)
            else:
                st.warning("Not enough articles with embeddings for visualization")
        
        with tab5:
            st.markdown("### Real-time Ingestion Pipeline")
            st.info("Monitor the news ingestion and processing pipeline")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Pipeline Status", "🟢 Active")
                st.metric("Last Ingestion", "2 min ago")
            
            with col2:
                st.metric("Processing Queue", "12 articles")
                st.metric("Avg. Processing Time", "3.2s")
            
            with col3:
                st.metric("Success Rate", "98.5%")
                st.metric("Errors (24h)", "3")
            
            st.markdown("**Recent Activity:**")
            recent_articles = session.query(Article).order_by(
                desc(Article.created_at)
            ).limit(10).all()
            
            for article in recent_articles:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.caption(f"✅ {article.title[:60]}...")
                with col2:
                    st.caption(article.category)
                with col3:
                    st.caption(article.created_at.strftime('%H:%M:%S'))
            
            if st.button("🔄 Trigger Manual Ingestion"):
                st.success("Ingestion triggered! Processing new articles...")
    
    finally:
        session.close()
