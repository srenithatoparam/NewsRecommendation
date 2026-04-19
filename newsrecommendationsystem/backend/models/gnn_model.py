import networkx as nx
import numpy as np
from typing import List, Dict, Tuple
from sklearn.preprocessing import normalize
from collections import defaultdict

class GraphSAGEModel:
    """
    Graph Neural Network implementation using NetworkX.
    Implements GraphSAGE-like aggregation for user-article interaction modeling.
    """
    
    def __init__(self, embedding_dim=768, num_layers=2):
        self.embedding_dim = embedding_dim
        self.num_layers = num_layers
        self.graph = nx.DiGraph()
        self.node_embeddings = {}
        
    def add_node(self, node_id: str, node_type: str, features: List[float]):
        self.graph.add_node(node_id, node_type=node_type)
        self.node_embeddings[node_id] = np.array(features)
    
    def add_edge(self, source_id: str, target_id: str, weight: float = 1.0, edge_type: str = "interaction"):
        self.graph.add_edge(source_id, target_id, weight=weight, edge_type=edge_type)
    
    def aggregate_neighbors(self, node_id: str, layer: int = 0) -> np.ndarray:
        if node_id not in self.graph:
            return np.zeros(self.embedding_dim)
        
        neighbors = list(self.graph.neighbors(node_id))
        
        if not neighbors:
            return self.node_embeddings.get(node_id, np.zeros(self.embedding_dim))
        
        neighbor_embeddings = []
        weights = []
        
        for neighbor in neighbors:
            if neighbor in self.node_embeddings:
                neighbor_embeddings.append(self.node_embeddings[neighbor])
                edge_data = self.graph.get_edge_data(node_id, neighbor)
                weights.append(edge_data.get('weight', 1.0) if edge_data else 1.0)
        
        if not neighbor_embeddings:
            return self.node_embeddings.get(node_id, np.zeros(self.embedding_dim))
        
        neighbor_embeddings = np.array(neighbor_embeddings)
        weights = np.array(weights).reshape(-1, 1)
        
        weighted_avg = np.sum(neighbor_embeddings * weights, axis=0) / (np.sum(weights) + 1e-8)
        
        node_emb = self.node_embeddings.get(node_id, np.zeros(self.embedding_dim))
        combined = np.concatenate([node_emb, weighted_avg])
        
        return combined[:self.embedding_dim]
    
    def get_user_embedding(self, user_id: str) -> np.ndarray:
        user_node = f"user_{user_id}"
        
        if user_node not in self.graph:
            return np.zeros(self.embedding_dim)
        
        embedding = self.aggregate_neighbors(user_node)
        
        return normalize(embedding.reshape(1, -1))[0]
    
    def get_article_embedding(self, article_id: int) -> np.ndarray:
        article_node = f"article_{article_id}"
        
        if article_node not in self.graph:
            return np.zeros(self.embedding_dim)
        
        return self.node_embeddings.get(article_node, np.zeros(self.embedding_dim))
    
    def compute_similarity(self, user_id: str, article_id: int) -> float:
        user_emb = self.get_user_embedding(user_id)
        article_emb = self.get_article_embedding(article_id)
        
        similarity = np.dot(user_emb, article_emb) / (np.linalg.norm(user_emb) * np.linalg.norm(article_emb) + 1e-8)
        
        return float(similarity)
    
    def get_community_score(self, user_id: str, article_id: int) -> float:
        user_node = f"user_{user_id}"
        article_node = f"article_{article_id}"
        
        if user_node not in self.graph or article_node not in self.graph:
            return 0.0
        
        try:
            common_neighbors = len(list(nx.common_neighbors(self.graph.to_undirected(), user_node, article_node)))
            return min(common_neighbors / 10.0, 1.0)
        except:
            return 0.0
    
    def update_from_click(self, user_id: str, article_id: int, liked: bool = True):
        user_node = f"user_{user_id}"
        article_node = f"article_{article_id}"
        
        weight = 1.5 if liked else 0.5
        
        if self.graph.has_edge(user_node, article_node):
            self.graph[user_node][article_node]['weight'] += weight
        else:
            self.add_edge(user_node, article_node, weight=weight, edge_type="click")

gnn_model = GraphSAGEModel()
