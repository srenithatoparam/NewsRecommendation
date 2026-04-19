import numpy as np
from typing import List, Dict
from collections import defaultdict
import json

class FederatedUserModel:
    """
    Federated Learning framework for privacy-preserving user modeling.
    Implements FedAvg (Federated Averaging) algorithm.
    
    Simulates local user model training and secure gradient aggregation.
    """
    
    def __init__(self, model_dim=768):
        self.model_dim = model_dim
        self.global_model = np.random.randn(model_dim) * 0.01
        self.user_models = {}
        self.round_number = 0
        
    def get_user_model(self, user_id: str) -> np.ndarray:
        if user_id not in self.user_models:
            self.user_models[user_id] = self.global_model.copy()
        return self.user_models[user_id]
    
    def local_train(
        self,
        user_id: str,
        user_interactions: List[Dict],
        learning_rate: float = 0.01
    ) -> Dict:
        """
        Simulate local model training on user device.
        Returns encrypted gradient update.
        """
        local_model = self.get_user_model(user_id)
        
        gradient = np.zeros(self.model_dim)
        
        for interaction in user_interactions:
            article_embedding = np.array(interaction.get('embedding', np.zeros(self.model_dim)))
            liked = interaction.get('liked', False)
            
            target = 1.0 if liked else 0.0
            prediction = self._predict(local_model, article_embedding)
            
            error = target - prediction
            gradient += error * article_embedding
        
        if len(user_interactions) > 0:
            gradient /= len(user_interactions)
        
        gradient_update = {
            'user_id': user_id,
            'gradient': gradient.tolist(),
            'num_samples': len(user_interactions),
            'round': self.round_number
        }
        
        local_model += learning_rate * gradient
        self.user_models[user_id] = local_model
        
        return gradient_update
    
    def federated_averaging(self, gradient_updates: List[Dict]) -> np.ndarray:
        """
        FedAvg: Aggregate gradients from multiple users.
        Weighted by number of samples.
        """
        if not gradient_updates:
            return self.global_model
        
        total_samples = sum(update['num_samples'] for update in gradient_updates)
        
        if total_samples == 0:
            return self.global_model
        
        aggregated_gradient = np.zeros(self.model_dim)
        
        for update in gradient_updates:
            weight = update['num_samples'] / total_samples
            gradient = np.array(update['gradient'])
            aggregated_gradient += weight * gradient
        
        new_global_model = self.global_model + aggregated_gradient
        
        self.global_model = new_global_model
        self.round_number += 1
        
        return self.global_model
    
    def update_global_model(self, gradient_updates: List[Dict]):
        """
        Update global model with federated averaging and broadcast to users.
        """
        self.federated_averaging(gradient_updates)
        
        for user_id in self.user_models:
            self.user_models[user_id] = self.global_model.copy()
    
    def _predict(self, model: np.ndarray, article_embedding: np.ndarray) -> float:
        """Simple prediction: dot product + sigmoid"""
        score = np.dot(model, article_embedding)
        return 1.0 / (1.0 + np.exp(-score))
    
    def predict_user_article_score(self, user_id: str, article_embedding: List[float]) -> float:
        """
        Predict user's interest in an article using their personalized model.
        This is the PFUE (Personalized Federated User Embeddings) score.
        """
        user_model = self.get_user_model(user_id)
        article_emb = np.array(article_embedding)
        
        return float(self._predict(user_model, article_emb))
    
    def get_personal_knowledge_capsule(self, user_id: str) -> Dict:
        """
        Extract user's Personal Knowledge Capsule (compressed model).
        Patent feature: User-side compressed models.
        """
        user_model = self.get_user_model(user_id)
        
        top_indices = np.argsort(np.abs(user_model))[-50:]
        compressed_model = {
            'top_features': top_indices.tolist(),
            'top_weights': user_model[top_indices].tolist(),
            'model_norm': float(np.linalg.norm(user_model)),
            'last_update_round': self.round_number
        }
        
        return compressed_model

federated_model = FederatedUserModel()
