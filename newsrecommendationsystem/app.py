import streamlit as st
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="Streamlit News - Hyper-Personalized News Intelligence",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

from frontend.components import sidebar, news_cards
from frontend.components.auth_page import render_auth_page
from backend.db.models import get_session, Article, User, Click
from backend.services.gemini_embeddings import embedding_service
from backend.models.gnn_model import gnn_model
from backend.models.llm_reranker import llm_reranker
from backend.models.fusion_model import fusion_model
from backend.models.federated_user_model import federated_model
from backend.services.recommendation_engine import RecommendationEngine
from backend.services.news_update_service import news_update_service

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'page' not in st.session_state:
    st.session_state.page = 'For You'

if 'news_fetched' not in st.session_state:
    st.session_state.news_fetched = False

if 'model_weights' not in st.session_state:
    st.session_state.model_weights = {
        'alpha': 0.25,
        'beta': 0.30,
        'gamma': 0.25,
        'delta': 0.20
    }

if 'feature_toggles' not in st.session_state:
    st.session_state.feature_toggles = {
        'use_semantic': True,
        'use_gnn': True,
        'use_llm': True,
        'use_federated': True
    }

def load_custom_css():
    st.markdown("""
    <style>
    .main {
        background-color: #f5f7fa;
    }
    
    .stApp {
        background-color: #f5f7fa;
    }
    
    [data-testid="stSidebar"] {
        background-color: #1a202c;
        color: #ffffff;
    }
    
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] .stRadio label {
        color: #ffffff !important;
        font-size: 1.05em;
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }
    
    .news-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .news-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }
    
    .news-title {
        font-size: 1.3em;
        font-weight: 600;
        color: #0a0e1a;
        margin-bottom: 10px;
    }
    
    .news-meta {
        color: #4a5568;
        font-size: 0.95em;
        margin-bottom: 12px;
        font-weight: 500;
    }
    
    .category-tag {
        display: inline-block;
        background: #3182ce;
        color: white;
        padding: 5px 14px;
        border-radius: 12px;
        font-size: 0.8em;
        margin-right: 8px;
        margin-bottom: 8px;
        font-weight: 600;
    }
    
    .score-badge {
        display: inline-block;
        background: #38a169;
        color: white;
        padding: 5px 12px;
        border-radius: 8px;
        font-size: 0.85em;
        font-weight: 700;
    }
    
    .trending-item {
        padding: 15px;
        border-left: 4px solid #3182ce;
        margin-bottom: 12px;
        background: white;
        border-radius: 6px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    
    h1 {
        color: #0a0e1a;
        font-weight: 700;
        font-size: 2.2em;
    }
    
    h2 {
        color: #1a202c;
        font-weight: 600;
        font-size: 1.6em;
    }
    
    h3 {
        color: #2d3748;
        font-weight: 600;
        font-size: 1.3em;
    }
    
    p, div, span, label {
        color: #2d3748;
    }
    
    .stMarkdown {
        color: #2d3748;
    }
    
    .stButton button {
        border-radius: 8px;
        font-weight: 600;
        background-color: #3182ce;
        color: white;
    }
    
    .stButton button:hover {
        background-color: #2c5aa0;
    }
    
    .stTextInput label,
    .stSelectbox label,
    .stMultiselect label,
    .stSlider label {
        color: #1a202c;
        font-weight: 600;
        font-size: 1.05em;
    }
    </style>
    """, unsafe_allow_html=True)

load_custom_css()

if not st.session_state.authenticated:
    render_auth_page()
else:
    if not st.session_state.news_fetched:
        with st.spinner('Fetching latest news from around the world...'):
            try:
                news_update_service.refresh_news_if_needed(max_age_hours=6)
                st.session_state.news_fetched = True
            except Exception as e:
                st.warning(f"Could not fetch latest news: {e}")
    
    recommendation_engine = RecommendationEngine(
        embedding_service=embedding_service,
        gnn_model=gnn_model,
        federated_model=federated_model,
        llm_reranker=llm_reranker,
        fusion_model=fusion_model
    )
    
    st.session_state.page = sidebar.render_sidebar()
    
    if st.session_state.page == 'For You':
        from frontend.components.for_you_page import render_for_you_page
        render_for_you_page(recommendation_engine)
    
    elif st.session_state.page == 'Trending News':
        from frontend.components.trending_page import render_trending_page
        render_trending_page()
    
    elif st.session_state.page == 'Categories':
        from frontend.components.categories_page import render_categories_page
        render_categories_page()
    
    elif st.session_state.page == 'Saved Articles':
        from frontend.components.saved_page import render_saved_page
        render_saved_page()
    
    elif st.session_state.page == 'User Profile':
        from frontend.components.profile_page import render_profile_page
        render_profile_page()
    
    elif st.session_state.page == 'Settings':
        from frontend.components.settings_page import render_settings_page
        render_settings_page(fusion_model)
    
    elif st.session_state.page == 'Admin Dashboard':
        from frontend.components.admin_dashboard import render_admin_dashboard
        render_admin_dashboard()
    
    elif st.session_state.page == 'Add Article':
        from frontend.components.add_article_page import render_add_article_page
        render_add_article_page()
