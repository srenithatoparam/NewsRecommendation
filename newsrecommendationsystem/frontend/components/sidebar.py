import streamlit as st

def render_sidebar():
    """
    Render the dark sidebar navigation matching the mockup design.
    """
    with st.sidebar:
        st.markdown("""
        <div style='text-align: center; padding: 20px 0;'>
            <div style='font-size: 3em; color: #4299e1;'>📰</div>
            <div style='font-size: 1.5em; font-weight: 700; color: white; margin-top: 10px;'>
                STREAMLIT NEWS
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        menu_items = [
            ("For You", "⭐"),
            ("Trending News", "🔥"),
            ("Categories", "📑"),
            ("Saved Articles", "🔖"),
            ("User Profile", "👤"),
            ("Settings", "⚙️"),
            ("Admin Dashboard", "📊"),
            ("Add Article", "➕"),
        ]
        
        page = st.session_state.get('page', 'For You')
        
        for item_name, icon in menu_items:
            if st.button(
                f"{icon} {item_name}",
                key=f"nav_{item_name}",
                use_container_width=True,
                type="primary" if page == item_name else "secondary"
            ):
                page = item_name
                st.session_state.page = page
                st.rerun()
        
        st.markdown("---")
        
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; color: #a0aec0;'>
            <div style='display: flex; align-items: center; justify-content: center; margin-bottom: 10px;'>
                <div style='width: 40px; height: 40px; border-radius: 50%; background: #4a5568; 
                            display: flex; align-items: center; justify-content: center; margin-right: 12px;'>
                    👤
                </div>
                <div>
                    <div style='font-weight: 600; color: white;'>Welcome, {st.session_state.get('current_user', 'Guest')}!</div>
                </div>
            </div>
            <div style='font-size: 0.85em; margin-top: 15px;'>
                Your personal news assistant<br/>
                Tailored just for you.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            st.session_state.authenticated = False
            st.session_state.current_user = None
            st.session_state.news_fetched = False
            st.rerun()
        
        return page
