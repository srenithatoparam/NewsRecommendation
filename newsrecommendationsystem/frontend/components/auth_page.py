import streamlit as st
from backend.services.auth_service import auth_service

def render_auth_page():
    """Render authentication page with signup/login"""
    
    st.markdown("<h1 style='text-align: center;'>📰 Personalized News Intelligence System</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #4a5568; font-size: 1.2em;'>AI-Powered News Recommendations using GNNs, LLMs, Semantic Analysis & Federated Learning</p>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔐 Login", "✨ Sign Up"])
    
    with tab1:
        render_login()
    
    with tab2:
        render_signup()

def render_login():
    """Render login form"""
    st.markdown("### Welcome Back!")
    st.markdown("Login to access your personalized news feed")
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        col1, col2, col3 = st.columns([1,1,1])
        with col2:
            submit = st.form_submit_button("Login", use_container_width=True)
        
        if submit:
            if not username or not password:
                st.error("Please enter both username and password")
            else:
                result = auth_service.login(username, password)
                
                if result['success']:
                    st.session_state.authenticated = True
                    st.session_state.current_user = username
                    st.session_state.user_email = result.get('email', '')
                    st.success(f"Welcome back, {username}!")
                    st.rerun()
                else:
                    st.error(result['message'])

def render_signup():
    """Render signup form"""
    st.markdown("### Create Your Account")
    st.markdown("Join to get personalized news recommendations powered by AI")
    
    with st.form("signup_form"):
        username = st.text_input("Username", placeholder="Choose a username")
        email = st.text_input("Email", placeholder="your.email@example.com")
        password = st.text_input("Password", type="password", placeholder="Create a strong password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
        
        st.markdown("**Select Your Interests:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            tech = st.checkbox("Technology", value=True)
            science = st.checkbox("Science", value=True)
            business = st.checkbox("Business", value=True)
        
        with col2:
            health = st.checkbox("Health", value=False)
            sports = st.checkbox("Sports", value=False)
            entertainment = st.checkbox("Entertainment", value=False)
        
        with col3:
            politics = st.checkbox("Politics", value=False)
            environment = st.checkbox("Environment", value=False)
        
        col1, col2, col3 = st.columns([1,1,1])
        with col2:
            submit = st.form_submit_button("Create Account", use_container_width=True)
        
        if submit:
            if not username or not email or not password:
                st.error("Please fill in all required fields")
            elif password != confirm_password:
                st.error("Passwords do not match")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters")
            else:
                categories = []
                if tech: categories.append('Technology')
                if science: categories.append('Science')
                if business: categories.append('Business')
                if health: categories.append('Health')
                if sports: categories.append('Sports')
                if entertainment: categories.append('Entertainment')
                if politics: categories.append('Politics')
                if environment: categories.append('Environment')
                
                if not categories:
                    categories = ['Technology', 'Science', 'Business']
                
                preferences = {
                    'categories': categories,
                    'interests': []
                }
                
                result = auth_service.signup(username, email, password, preferences)
                
                if result['success']:
                    st.success("Account created successfully! Please login.")
                    st.balloons()
                else:
                    st.error(result['message'])
