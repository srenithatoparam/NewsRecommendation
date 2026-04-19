import numpy as np
from typing import Dict, List
from sklearn.preprocessing import minmax_scale

class TrinityHybridRecommendationGraph:
    """
    Trinity Hybrid Recommendation Graph (THRG) - Patent-Ready Innovation
    
    Implements the novel fusion algorithm:
    FinalScore = α*PFUE + β*SNEG + γ*LRCG + δ*GNN-community-score
    
    Where:
    - PFUE: Personalized Federated User Embeddings
    - SNEG: Semantic News Embedding Graph  
    - LRCG: LLM-Reranked Context Graph
    - GNN: Graph Neural Network community score
    """
    
    def __init__(
        self,
        alpha: float = 0.25,  # PFUE weight
        beta: float = 0.30,   # SNEG weight  
        gamma: float = 0.25,  # LRCG weight
        delta: float = 0.20   # GNN weight
    ):
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.delta = delta
        self._validate_weights()
    
    def _validate_weights(self):
        total = self.alpha + self.beta + self.gamma + self.delta
        if not (0.99 <= total <= 1.01):
            print(f"Warning: Weights sum to {total}, normalizing...")
            norm = total
            self.alpha /= norm
            self.beta /= norm
            self.gamma /= norm
            self.delta /= norm
    
    def update_weights(self, alpha: float = None, beta: float = None, gamma: float = None, delta: float = None):
        if alpha is not None:
            self.alpha = alpha
        if beta is not None:
            self.beta = beta
        if gamma is not None:
            self.gamma = gamma
        if delta is not None:
            self.delta = delta
        self._validate_weights()
    
    def compute_fusion_score(
        self,
        pfue_score: float,      # Federated user embedding score
        sneg_score: float,      # Semantic similarity score
        lrcg_score: float,      # LLM reranking score
        gnn_score: float        # GNN community score
    ) -> float:
        """
        Compute the final Trinity Hybrid score.
        All input scores should be normalized to [0, 1].
        """
        final_score = (
            self.alpha * pfue_score +
            self.beta * sneg_score +
            self.gamma * lrcg_score +
            self.delta * gnn_score
        )
        
        return float(np.clip(final_score, 0.0, 1.0))
    
    def rank_articles(
        self,
        articles: List[Dict],
        pfue_scores: Dict[int, float],
        sneg_scores: Dict[int, float],
        lrcg_scores: Dict[int, float],
        gnn_scores: Dict[int, float]
    ) -> List[Dict]:
        """
        Rank articles using Trinity Hybrid fusion.
        
        Returns articles with computed fusion scores.
        """
        scored_articles = []
        
        for article in articles:
            article_id = article['id']
            
            pfue = pfue_scores.get(article_id, 0.0)
            sneg = sneg_scores.get(article_id, 0.0)
            lrcg = lrcg_scores.get(article_id, 0.0)
            gnn = gnn_scores.get(article_id, 0.0)
            
            fusion_score = self.compute_fusion_score(pfue, sneg, lrcg, gnn)
            
            scored_articles.append({
                **article,
                'fusion_score': fusion_score,
                'score_breakdown': {
                    'pfue': pfue,
                    'sneg': sneg,
                    'lrcg': lrcg,
                    'gnn': gnn,
                    'final': fusion_score
                }
            })
        
        scored_articles.sort(key=lambda x: x['fusion_score'], reverse=True)
        
        return scored_articles
    
    def explain_score(self, score_breakdown: Dict) -> str:
        """Generate human-readable explanation of the fusion score."""
        explanations = []
        
        if score_breakdown['pfue'] > 0.5:
            explanations.append(f"Your personal model strongly predicts this ({score_breakdown['pfue']:.1%})")
        
        if score_breakdown['sneg'] > 0.6:
            explanations.append(f"High semantic match with your interests ({score_breakdown['sneg']:.1%})")
        
        if score_breakdown['lrcg'] > 0.7:
            explanations.append(f"AI identified strong contextual relevance ({score_breakdown['lrcg']:.1%})")
        
        if score_breakdown['gnn'] > 0.5:
            explanations.append(f"Similar users engaged with this ({score_breakdown['gnn']:.1%})")
        
        if not explanations:
            explanations.append("Matches your general preferences")
        
        return " | ".join(explanations)

fusion_model = TrinityHybridRecommendationGraph()
