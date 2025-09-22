import os
from supabase import create_client, Client
from django.conf import settings

class SupabaseClient:
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            url = settings.SUPABASE_URL
            key = settings.SUPABASE_KEY
            
            if not url or not key:
                raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
            
            self._client = create_client(url, key)
    
    @property
    def client(self) -> Client:
        return self._client
    
    def authenticate_user(self, email: str, password: str):
        """Authenticate user with Supabase"""
        try:
            response = self._client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def register_user(self, email: str, password: str, metadata=None):
        """Register new user with Supabase"""
        try:
            response = self._client.auth.sign_up({
                "email": email,
                "password": password,
                "options": {"data": metadata} if metadata else {}
            })
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def sign_out_user(self):
        """Sign out current user"""
        try:
            response = self._client.auth.sign_out()
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def get_user(self, access_token: str):
        """Get user details from access token"""
        try:
            response = self._client.auth.get_user(access_token)
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def insert_data(self, table: str, data: dict):
        """Insert data into Supabase table"""
        try:
            response = self._client.table(table).insert(data).execute()
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def select_data(self, table: str, filters=None):
        """Select data from Supabase table"""
        try:
            query = self._client.table(table).select("*")
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            response = query.execute()
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def update_data(self, table: str, data: dict, filters: dict):
        """Update data in Supabase table"""
        try:
            query = self._client.table(table).update(data)
            for key, value in filters.items():
                query = query.eq(key, value)
            response = query.execute()
            return response
        except Exception as e:
            return {"error": str(e)}
    
    def delete_data(self, table: str, filters: dict):
        """Delete data from Supabase table"""
        try:
            query = self._client.table(table).delete()
            for key, value in filters.items():
                query = query.eq(key, value)
            response = query.execute()
            return response
        except Exception as e:
            return {"error": str(e)}

# Global instance
supabase_client = SupabaseClient()