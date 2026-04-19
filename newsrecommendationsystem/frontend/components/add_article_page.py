import streamlit as st
from backend.db.models import get_session, Article
from backend.services.gemini_embeddings import embedding_service
from backend.models.gnn_model import gnn_model
from datetime import datetime

def render_add_article_page():
    """
    Admin feature to add new articles manually with real-time embedding generation.
    """
    st.markdown("# Add New Article ➕")
    st.markdown("Real-time news ingestion with automatic embedding and graph updates")
    
    with st.form("add_article_form"):
        title = st.text_input("Article Title", placeholder="Enter article title...")
        
        content = st.text_area("Article Content", height=200, placeholder="Enter full article content...")
        
        col1, col2 = st.columns(2)
        
        with col1:
            url = st.text_input("Article URL", placeholder="https://example.com/article")
            source = st.text_input("Source", placeholder="TechNews, ScienceDaily, etc.")
        
        with col2:
            category = st.selectbox("Category", [
                'Technology', 'Science', 'Finance', 'Health & Wellness',
                'Entertainment', 'Sports', 'Global Politics', 'Environment',
                'Artificial Intelligence', 'Blockchain', 'Space Exploration',
                'Quantum Computing', 'Sustainable Living', 'Fitness'
            ])
        
        submitted = st.form_submit_button("🚀 Add Article", type="primary")
        
        if submitted:
            if not title or not content:
                st.error("Please fill in both title and content")
            else:
                with st.spinner("Generating embeddings and updating graph..."):
                    session = get_session()
                    
                    try:
                        text_for_embedding = title + " " + content[:500]
                        embedding = embedding_service.encode_single(text_for_embedding)
                        
                        new_article = Article(
                            title=title,
                            content=content,
                            url=url or f"https://news-source.com/article/{datetime.utcnow().timestamp()}",
                            source=source or "Manual Entry",
                            category=category,
                            published_at=datetime.utcnow(),
                            embedding=embedding,
                            sentiment=0.7
                        )
                        
                        session.add(new_article)
                        session.commit()
                        
                        article_id = new_article.id
                        
                        gnn_model.add_node(f"article_{article_id}", "article", embedding)
                        
                        st.success(f"✅ Article added successfully! ID: {article_id}")
                        st.balloons()
                        
                        st.markdown("**Article Details:**")
                        st.markdown(f"- **Title:** {title}")
                        st.markdown(f"- **Category:** {category}")
                        st.markdown(f"- **Embedding Dimension:** {len(embedding)}")
                        st.markdown(f"- **Added to GNN Graph:** Yes")
                        
                    except Exception as e:
                        st.error(f"Error adding article: {e}")
                        session.rollback()
                    finally:
                        session.close()
    
    st.markdown("---")
    st.markdown("### Recently Added Articles")
    
    session = get_session()
    try:
        recent_articles = session.query(Article).order_by(Article.created_at.desc()).limit(10).all()
        
        for idx, article in enumerate(recent_articles, 1):
            with st.expander(f"{idx}. {article.title}", expanded=False):
                st.markdown(f"**Category:** {article.category}")
                st.markdown(f"**Source:** {article.source}")
                st.markdown(f"**Published:** {article.published_at.strftime('%Y-%m-%d %H:%M')}")
                st.markdown(f"**Embedding:** {'✅ Generated' if article.embedding else '❌ Missing'}")
    finally:
        session.close()
