import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

class Article(Base):
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    url = Column(String(1000), unique=True)
    source = Column(String(200))
    category = Column(String(100))
    published_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    embedding = Column(JSON)  
    entities = Column(JSON)  
    topics = Column(JSON)  
    sentiment = Column(Float)
    
    clicks = relationship("Click", back_populates="article")
    
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    preferences = Column(JSON)  
    federated_model = Column(JSON)  
    embedding = Column(JSON)  
    
    clicks = relationship("Click", back_populates="user")
    intent_graphs = relationship("UserIntentGraph", back_populates="user")
    transparency_logs = relationship("TransparencyLedger", back_populates="user")

class Click(Base):
    __tablename__ = 'clicks'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    article_id = Column(Integer, ForeignKey('articles.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    duration = Column(Float)  
    liked = Column(Boolean)
    bookmarked = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="clicks")
    article = relationship("Article", back_populates="clicks")

class Embedding(Base):
    __tablename__ = 'embeddings'
    
    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey('articles.id'))
    embedding_vector = Column(JSON)  
    embedding_type = Column(String(50))  
    created_at = Column(DateTime, default=datetime.utcnow)

class FederatedUpdate(Base):
    __tablename__ = 'federated_updates'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    gradient_update = Column(JSON)  
    timestamp = Column(DateTime, default=datetime.utcnow)
    round_number = Column(Integer)

class GNNGraphEdge(Base):
    __tablename__ = 'gnn_graph_edges'
    
    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, nullable=False)
    target_id = Column(Integer, nullable=False)
    source_type = Column(String(50))  
    target_type = Column(String(50))
    weight = Column(Float, default=1.0)
    edge_type = Column(String(100))  
    created_at = Column(DateTime, default=datetime.utcnow)

class UserIntentGraph(Base):
    __tablename__ = 'user_intent_graph'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    intent = Column(String(200))
    sentiment = Column(String(50))
    topics = Column(JSON)
    stance = Column(String(100))
    entities = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="intent_graphs")

class TransparencyLedger(Base):
    __tablename__ = 'transparency_ledger'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    article_id = Column(Integer, ForeignKey('articles.id'), nullable=False)
    recommendation_score = Column(Float)
    semantic_score = Column(Float)
    gnn_score = Column(Float)
    llm_score = Column(Float)
    federated_score = Column(Float)
    explanation = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="transparency_logs")

class InterestDrift(Base):
    __tablename__ = 'interest_drift'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category = Column(String(100))
    interest_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    week_number = Column(Integer)

def get_engine():
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable not set")
    engine = create_engine(database_url)
    return engine

def init_db():
    engine = get_engine()
    Base.metadata.create_all(engine)
    return engine

def get_session():
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()
