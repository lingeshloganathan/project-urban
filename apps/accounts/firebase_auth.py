"""
Firebase Authentication utilities.
"""
import os
import firebase_admin
from firebase_admin import credentials, auth
from django.conf import settings


# Initialize Firebase Admin SDK
_firebase_app = None


def get_firebase_app():
    """Get or initialize Firebase app."""
    global _firebase_app
    
    if _firebase_app is None:
        cred_path = settings.FIREBASE_CREDENTIALS_PATH
        
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            _firebase_app = firebase_admin.initialize_app(cred)
        else:
            # For development without credentials file
            # Firebase Admin SDK can work without credentials for verification only
            try:
                _firebase_app = firebase_admin.initialize_app()
            except ValueError:
                # App already initialized
                _firebase_app = firebase_admin.get_app()
    
    return _firebase_app


def verify_firebase_token(id_token):
    """
    Verify Firebase ID token and return decoded token.
    
    Args:
        id_token: Firebase ID token from client
        
    Returns:
        Decoded token dict or None if invalid
    """
    try:
        get_firebase_app()
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception as e:
        print(f"Firebase token verification failed: {e}")
        return None


def get_firebase_user(uid):
    """
    Get Firebase user by UID.
    
    Args:
        uid: Firebase user UID
        
    Returns:
        Firebase user record or None
    """
    try:
        get_firebase_app()
        return auth.get_user(uid)
    except Exception as e:
        print(f"Failed to get Firebase user: {e}")
        return None


def create_custom_token(uid, claims=None):
    """
    Create a custom Firebase token for a user.
    
    Args:
        uid: User UID
        claims: Optional additional claims
        
    Returns:
        Custom token string or None
    """
    try:
        get_firebase_app()
        return auth.create_custom_token(uid, claims)
    except Exception as e:
        print(f"Failed to create custom token: {e}")
        return None


def send_firebase_notification(tokens, title, body, data=None):
    """
    Send push notification via Firebase Cloud Messaging.
    
    Args:
        tokens: List of FCM device tokens
        title: Notification title
        body: Notification body
        data: Optional data payload
        
    Returns:
        Batch response or None
    """
    try:
        from firebase_admin import messaging
        
        get_firebase_app()
        
        message = messaging.MulticastMessage(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data=data or {},
            tokens=tokens,
        )
        
        response = messaging.send_multicast(message)
        return response
    except Exception as e:
        print(f"Failed to send Firebase notification: {e}")
        return None
