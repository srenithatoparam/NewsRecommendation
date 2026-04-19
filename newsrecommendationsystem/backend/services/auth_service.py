from backend.db.models import get_session, User
from datetime import datetime
import hashlib
import json

class AuthService:
    """
    User authentication and management service.
    Handles signup, login, and user preferences.
    """
    
    @staticmethod
    def signup(username: str, email: str, password: str, preferences=None):
        """Create a new user account"""
        session = get_session()
        
        try:
            existing_user = session.query(User).filter_by(username=username).first()
            if existing_user:
                return {'success': False, 'message': 'Username already exists'}
            
            existing_email = session.query(User).filter_by(email=email).first()
            if existing_email:
                return {'success': False, 'message': 'Email already registered'}
            
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            if preferences:
                user_preferences = preferences.copy()
                user_preferences['password_hash'] = password_hash
            else:
                user_preferences = {
                    'categories': ['Technology', 'Science', 'Business'],
                    'interests': [],
                    'password_hash': password_hash
                }
            
            new_user = User(
                username=username,
                email=email,
                preferences=user_preferences,
                federated_model={},
                embedding=[]
            )
            
            session.add(new_user)
            session.commit()
            
            return {'success': True, 'message': 'Account created successfully', 'user_id': new_user.id}
            
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Error creating account: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def login(username: str, password: str):
        """Authenticate user login"""
        session = get_session()
        
        try:
            user = session.query(User).filter_by(username=username).first()
            
            if not user:
                return {'success': False, 'message': 'User not found'}
            
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            stored_hash = user.preferences.get('password_hash', '')
            
            if password_hash != stored_hash:
                return {'success': False, 'message': 'Invalid password'}
            
            return {
                'success': True,
                'message': 'Login successful',
                'user_id': user.id,
                'username': user.username,
                'email': user.email
            }
            
        except Exception as e:
            return {'success': False, 'message': f'Login error: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_user(username: str):
        """Get user by username"""
        session = get_session()
        try:
            user = session.query(User).filter_by(username=username).first()
            return user
        finally:
            session.close()
    
    @staticmethod
    def update_preferences(username: str, preferences: dict):
        """Update user preferences"""
        session = get_session()
        
        try:
            user = session.query(User).filter_by(username=username).first()
            if not user:
                return {'success': False, 'message': 'User not found'}
            
            password_hash = user.preferences.get('password_hash', '')
            new_prefs = {**preferences, 'password_hash': password_hash}
            user.preferences = new_prefs
            
            session.commit()
            return {'success': True, 'message': 'Preferences updated'}
            
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Error updating preferences: {str(e)}'}
        finally:
            session.close()

auth_service = AuthService()
