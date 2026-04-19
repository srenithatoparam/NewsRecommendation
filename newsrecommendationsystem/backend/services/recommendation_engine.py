import numpy as np
from typing import List, Dict
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime
from backend.services.click_tracker import log_recommendation

class RecommendationEngine:
    """
    Core recommendation engine integrating all components:
    - Semantic embeddings (SNEG)
    - GNN graph scores
    - Federated user models (PFUE)
    - LLM reranking (LRCG)
    - Trinity Hybrid Fusion (THRG)
    """
    
    def __init__(self, embedding_service, gnn_model, federated_model, llm_reranker, fusion_model):
        self.embedding_service = embedding_service
        self.gnn_model = gnn_model
        self.federated_model = federated_model
        self.llm_reranker = llm_reranker
        self.fusion_model = fusion_model
    
    def compute_semantic_scores(
        self,
        user_embedding: np.ndarray,
        article_embeddings: List[np.ndarray]
    ) -> Dict[int, float]:
        """
        Compute SNEG (Semantic News Embedding Graph) scores.
        """
        scores = {}
        
        for idx, article_emb in enumerate(article_embeddings):
            similarity = cosine_similarity(
                user_embedding.reshape(1, -1),
                np.array(article_emb).reshape(1, -1)
            )[0][0]
            
            scores[idx] = float(max(0.0, min(1.0, (similarity + 1) / 2)))
        
        return scores
    
    def get_recommendations(
        self,
        user_id: str,
        candidate_articles: List[Dict],
        user_history: List[Dict] = None,
        top_k: int = 20,
        use_llm: bool = True,
        use_gnn: bool = True,
        use_federated: bool = True
    ) -> List[Dict]:
        """
        Generate personalized recommendations using Trinity Hybrid approach.
        """
        if not candidate_articles:
            return []
        
        user_embedding = self._get_user_embedding(user_id, user_history or [])
        
        pfue_scores = {}
        sneg_scores = {}
        gnn_scores = {}
        lrcg_scores = {article['id']: 0.5 for article in candidate_articles}
        
        for article in candidate_articles:
            article_id = article['id']
            article_embedding = article.get('embedding', [0.0] * 768)
            
            if use_federated:
                pfue_scores[article_id] = self.federated_model.predict_user_article_score(
                    user_id, article_embedding
                )
            else:
                pfue_scores[article_id] = 0.5
            
            sneg_scores[article_id] = self.compute_semantic_scores(
                user_embedding, [article_embedding]
            )[0]
            
            if use_gnn:
                gnn_scores[article_id] = self.gnn_model.compute_similarity(user_id, article_id)
            else:
                gnn_scores[article_id] = 0.5
        
        if use_llm and len(candidate_articles) <= 20:
            llm_results = self.llm_reranker.rerank_articles(
                user_history=user_history or [],
                candidate_articles=candidate_articles[:20],
                top_k=min(top_k, len(candidate_articles))
            )
            
            for ranked in llm_results.get('ranked_articles', []):
                article_id = ranked.get('article_id')
                if article_id:
                    lrcg_scores[article_id] = ranked.get('relevance_score', 0.5)
        
        ranked_articles = self.fusion_model.rank_articles(
            articles=candidate_articles,
            pfue_scores=pfue_scores,
            sneg_scores=sneg_scores,
            lrcg_scores=lrcg_scores,
            gnn_scores=gnn_scores
        )
        
        for article in ranked_articles[:top_k]:
            try:
                user_id_int = int(user_id) if user_id.isdigit() else 1
                explanation = self.fusion_model.explain_score(article.get('score_breakdown', {}))
                
                log_recommendation(
                    user_id=user_id_int,
                    article_id=article['id'],
                    recommendation_score=article.get('fusion_score', 0.0),
                    semantic_score=article.get('score_breakdown', {}).get('sneg', 0.0),
                    gnn_score=article.get('score_breakdown', {}).get('gnn', 0.0),
                    llm_score=article.get('score_breakdown', {}).get('lrcg', 0.0),
                    federated_score=article.get('score_breakdown', {}).get('pfue', 0.0),
                    explanation=explanation
                )
            except Exception as e:
                print(f"Error logging recommendation: {e}")
        
        return ranked_articles[:top_k]
    
    def _get_user_embedding(self, user_id: str, user_history: List[Dict]) -> np.ndarray:
        """
        Compute user embedding from reading history.
        """
        if not user_history:
            return np.zeros(768)
        
        embeddings = []
        for article in user_history[-10:]:
            if 'embedding' in article:
                embeddings.append(np.array(article['embedding']))
        
        if not embeddings:
            return np.zeros(768)
        
        user_emb = np.mean(embeddings, axis=0)
        return user_emb / (np.linalg.norm(user_emb) + 1e-8)
    
    def explain_recommendation(
        self,
        article: Dict,
        user_profile: Dict,
        score_breakdown: Dict
    ) -> str:
        """
        Generate explanation for why an article was recommended.
        Part of User Transparency Ledger feature.
        """
        explanation = self.fusion_model.explain_score(score_breakdown)
        
        detailed_explanation = self.llm_reranker.generate_explanation(
            article=article,
            user_profile=user_profile,
            score_breakdown=score_breakdown
        )
        
        return detailed_explanation
