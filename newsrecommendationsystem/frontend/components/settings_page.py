import streamlit as st

def render_settings_page(fusion_model):
    """
    Render the Advanced Settings page with model weight sliders and feature toggles.
    """
    st.markdown("# Advanced Settings ⚙️")
    st.markdown("Fine-tune your recommendation engine")
    
    st.markdown("---")
    
    st.markdown("### Trinity Hybrid Model Weights")
    st.caption("Adjust the fusion algorithm weights (α, β, γ, δ)")
    
    st.info("""
    **Trinity Hybrid Recommendation Graph (THRG)**  
    FinalScore = α×PFUE + β×SNEG + γ×LRCG + δ×GNN
    
    - **PFUE**: Personalized Federated User Embeddings (your personal model)
    - **SNEG**: Semantic News Embedding Graph (content similarity)
    - **LRCG**: LLM-Reranked Context Graph (AI reasoning)
    - **GNN**: Graph Neural Network community score (social signals)
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        alpha = st.slider(
            "α (PFUE Weight) - Personal Model",
            0.0, 1.0,
            st.session_state.model_weights.get('alpha', 0.25),
            0.05,
            help="Weight for your personalized federated learning model"
        )
        
        beta = st.slider(
            "β (SNEG Weight) - Semantic Match",
            0.0, 1.0,
            st.session_state.model_weights.get('beta', 0.30),
            0.05,
            help="Weight for semantic content similarity"
        )
    
    with col2:
        gamma = st.slider(
            "γ (LRCG Weight) - AI Reasoning",
            0.0, 1.0,
            st.session_state.model_weights.get('gamma', 0.25),
            0.05,
            help="Weight for LLM contextual reranking"
        )
        
        delta = st.slider(
            "δ (GNN Weight) - Community Score",
            0.0, 1.0,
            st.session_state.model_weights.get('delta', 0.20),
            0.05,
            help="Weight for graph neural network community signals"
        )
    
    total_weight = alpha + beta + gamma + delta
    
    if abs(total_weight - 1.0) > 0.01:
        st.warning(f"⚠️ Weights should sum to 1.0 (currently {total_weight:.2f}). They will be normalized automatically.")
    else:
        st.success(f"✅ Weights sum to {total_weight:.2f}")
    
    if st.button("💾 Apply Weight Changes", type="primary"):
        st.session_state.model_weights = {
            'alpha': alpha,
            'beta': beta,
            'gamma': gamma,
            'delta': delta
        }
        
        fusion_model.update_weights(alpha=alpha, beta=beta, gamma=gamma, delta=delta)
        
        st.success("Model weights updated successfully!")
        st.balloons()
    
    st.markdown("---")
    
    st.markdown("### Feature Toggles")
    st.caption("Enable or disable specific recommendation components")
    
    col1, col2 = st.columns(2)
    
    with col1:
        use_semantic = st.checkbox(
            "🔤 Semantic Analysis",
            value=st.session_state.feature_toggles.get('use_semantic', True),
            help="Use semantic embeddings for content matching"
        )
        
        use_gnn = st.checkbox(
            "🕸️ Graph Neural Network",
            value=st.session_state.feature_toggles.get('use_gnn', True),
            help="Use GNN for community-based recommendations"
        )
    
    with col2:
        use_llm = st.checkbox(
            "🤖 LLM Reranking",
            value=st.session_state.feature_toggles.get('use_llm', True),
            help="Use AI for contextual reranking (slower but more accurate)"
        )
        
        use_federated = st.checkbox(
            "🔐 Federated Learning",
            value=st.session_state.feature_toggles.get('use_federated', True),
            help="Use your personal federated model for predictions"
        )
    
    if st.button("💾 Save Feature Settings", type="primary"):
        st.session_state.feature_toggles = {
            'use_semantic': use_semantic,
            'use_gnn': use_gnn,
            'use_llm': use_llm,
            'use_federated': use_federated
        }
        st.success("Feature settings saved!")
    
    st.markdown("---")
    
    st.markdown("### Recommendation Preferences")
    
    diversity = st.slider(
        "Content Diversity",
        0.0, 1.0, 0.7, 0.1,
        help="Higher values show more diverse content"
    )
    
    recency = st.slider(
        "Recency Bias",
        0.0, 1.0, 0.5, 0.1,
        help="Higher values prioritize recent articles"
    )
    
    if st.button("Reset to Defaults"):
        st.session_state.model_weights = {
            'alpha': 0.25,
            'beta': 0.30,
            'gamma': 0.25,
            'delta': 0.20
        }
        st.session_state.feature_toggles = {
            'use_semantic': True,
            'use_gnn': True,
            'use_llm': True,
            'use_federated': True
        }
        st.success("Settings reset to defaults!")
        st.rerun()
