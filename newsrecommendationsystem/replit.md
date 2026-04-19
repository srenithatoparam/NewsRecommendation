# Overview

This is a Hyper-Personalized Federated News Intelligence System - a patent-ready, advanced news recommendation platform that implements the novel **Trinity Hybrid Recommendation Graph (THRG)** architecture. The system combines Graph Neural Networks (GNNs), Large Language Models (LLMs), semantic embeddings, and federated learning to deliver explainable, privacy-preserving personalized news recommendations through an interactive Streamlit web interface.

The core innovation is the THRG fusion algorithm:
```
FinalScore = α×PFUE + β×SNEG + γ×LRCG + δ×GNN
```

Where each component contributes to the final recommendation score through weighted combination of personalized federated user embeddings, semantic news similarity, LLM contextual reasoning, and graph-based community signals.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit with custom component-based design
- **UI Pattern**: Multi-page application with sidebar navigation
- **Pages**: For You (personalized feed), Trending News, Categories, Saved Articles, User Profile, Settings, Admin Dashboard, Add Article
- **Design**: Dark-themed, modern card-based layout with real-time interactions
- **State Management**: Streamlit session state for user authentication, page navigation, model weights, and feature toggles

## Backend Architecture

### Database Layer
- **ORM**: SQLAlchemy with declarative base models
- **Models**: 
  - `Article`: News articles with embeddings, entities, topics, sentiment
  - `User`: User accounts with preferences, federated models, embeddings
  - `Click`: User-article interactions with duration, likes, bookmarks
  - `UserIntentGraph`: LLM-extracted user intents
  - `TransparencyLedger`: Explainability logs for recommendations
  - `InterestDrift`: Time-series tracking of changing user interests
- **Database**: SQLite (configurable to PostgreSQL via connection string)

### ML/AI Components

#### 1. Semantic Embeddings (SNEG)
- **Service**: `GeminiEmbeddingService`
- **Model**: Google Gemini `text-embedding-004`
- **Features**: Caching, batch processing, 768-dimensional embeddings
- **Purpose**: Content-based semantic similarity matching

#### 2. Graph Neural Network (GNN)
- **Implementation**: `GraphSAGEModel` using NetworkX
- **Architecture**: Multi-layer neighbor aggregation with weighted edges
- **Graph Structure**: Directed graph with user and article nodes
- **Features**: Community detection, PageRank scoring, dynamic graph updates
- **Purpose**: Capture social signals and interaction patterns

#### 3. Federated Learning (PFUE)
- **Implementation**: `FederatedUserModel`
- **Algorithm**: FedAvg (Federated Averaging)
- **Privacy**: Local model training, gradient aggregation
- **Features**: Per-user personalization without centralized data collection
- **Purpose**: Privacy-preserving user preference learning

#### 4. LLM Reranking (LRCG)
- **Service**: `LLMReranker`
- **Model**: Google Gemini 2.5 Pro
- **Features**: Context-aware reranking, explainability generation, structured output
- **Purpose**: Contextual understanding and reasoning for relevance

#### 5. Fusion Model (THRG)
- **Implementation**: `TrinityHybridRecommendationGraph`
- **Algorithm**: Weighted score combination with normalization
- **Tunability**: Dynamic weight adjustment (α, β, γ, δ)
- **Features**: Score breakdown, explainability, feature toggles
- **Purpose**: Optimal fusion of all signal sources

### Recommendation Engine
- **Service**: `RecommendationEngine`
- **Pipeline**: 
  1. Retrieve candidate articles
  2. Compute semantic scores (SNEG)
  3. Calculate GNN scores
  4. Get federated user model predictions (PFUE)
  5. LLM contextual reranking (LRCG)
  6. Trinity fusion and final ranking
- **Features**: Top-K selection, diversity filtering, real-time scoring
- **Logging**: Transparency ledger for explainability

### Data Services

#### News Ingestion
- **Primary**: `RealtimeNewsFetcher` using NewsAPI
- **Fallback**: `NewsScraper` with Trafilatura for web scraping
- **Categories**: Technology, Science, Business, Health, Sports, Entertainment, General
- **Processing**: Automatic embedding generation, entity extraction, topic classification

#### User Services
- **Authentication**: `AuthService` with password hashing (SHA-256)
- **Click Tracking**: `track_click` function updating database, GNN graph, and federated models
- **Interest Drift**: Weekly aggregation of category preferences
- **Intent Graphs**: LLM-powered intent extraction from user behavior

## Data Flow

1. **News Ingestion**: NewsAPI → Article storage → Embedding generation → GNN graph update
2. **User Interaction**: Click → Database → GNN edge update → Federated model training → Transparency log
3. **Recommendation Generation**: 
   - User profile → Candidate retrieval
   - Parallel scoring: Semantic + GNN + Federated + LLM
   - Trinity fusion → Ranked results
   - Transparency ledger logging

## Design Patterns

### Singleton Services
Global instances for:
- `embedding_service`: Shared embedding cache and API client
- `gnn_model`: Shared graph structure
- `federated_model`: Global federated learning coordinator
- `fusion_model`: Configurable fusion weights
- `llm_reranker`: LLM API client
- `news_update_service`: Scheduled news fetching

### Service Layer Pattern
Clean separation between:
- Data models (SQLAlchemy)
- Business logic (services)
- ML models (models)
- UI components (frontend)

### Component-Based UI
Modular Streamlit components for each page, reusable card renderers, centralized sidebar navigation.

# External Dependencies

## Third-Party APIs
- **Google Gemini AI**: 
  - Text embeddings (`text-embedding-004`)
  - LLM reranking and reasoning (`gemini-2.5-pro`)
  - Requires: `GEMINI_API_KEY` environment variable
  
- **NewsAPI**:
  - Real-time news headlines and articles
  - Requires: `NEWSAPI_KEY` environment variable
  - Optional: System works with sample data if key not provided

## Python Libraries

### Core Framework
- `streamlit`: Web UI framework
- `sqlalchemy`: ORM and database management

### ML/AI Stack
- `google-genai`: Gemini API client
- `networkx`: Graph neural network implementation
- `scikit-learn`: ML utilities (cosine similarity, normalization, preprocessing)
- `numpy`: Numerical computing

### Data Processing
- `pandas`: Data manipulation for analytics
- `trafilatura`: Web scraping and content extraction
- `requests`: HTTP client for API calls
- `pydantic`: Data validation for LLM outputs

### Visualization
- `plotly`: Interactive charts and graphs for admin dashboard

### Utilities
- `hashlib`: Password hashing
- `json`: Data serialization
- Standard library: `datetime`, `collections`, `typing`, `os`, `sys`

## Database
- **Current**: SQLite (file-based, embedded)
- **Production-ready**: PostgreSQL compatible (via SQLAlchemy connection string)
- **Schema**: Managed by SQLAlchemy ORM with automatic migrations via `init_db()`

## File Storage
- **Embedding Cache**: `data/embedding_cache.json` - Persistent cache for Gemini embeddings to reduce API calls
- **Database File**: SQLite file created on initialization

## Configuration
All configuration via environment variables:
- `GEMINI_API_KEY`: Required for embeddings and LLM features
- `NEWSAPI_KEY`: Optional for real-time news fetching
- Database connection string configurable in `models.py`