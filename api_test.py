import time
import requests
from typing import Optional, Dict, Any
from dataclasses import dataclass
import json
import os
from dotenv import load_dotenv

load_dotenv()
@dataclass
class TokenData:
    """Data class to hold token information"""
    access_token: str
    refresh_token: str
    expires_at: float
    token_type: str = "Bearer"

class JWTAuth:
    def __init__(self, auth_url: str, username: str, password: str, 
                 refresh_url: Optional[str] = None):
        """
        Initialize JWT authentication manager
        
        Args:
            auth_url: URL for initial authentication
            username: API username
            password: API password
            refresh_url: URL for token refresh (optional, defaults to auth_url)
        """
        self.auth_url = auth_url
        self.refresh_url = refresh_url or auth_url
        self.username = username
        self.password = password
        self.token_data: Optional[TokenData] = None
        self.session = requests.Session()
        
    def authenticate(self) -> bool:
        """Perform initial authentication with username/password"""
        auth_payload = {
            "username": self.username,
            "password": self.password
        }
        
        try:
            response = self.session.post(
                self.auth_url, 
                json=auth_payload, 
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(data)
            # Extract tokens from response (handle common field names)
            access_token = data.get('access') or data.get('token') or data.get('jwt')
            refresh_token = data.get('refresh') or data.get('refreshToken')
            expires_in = data.get('expires_in', 3600)  # Default to 1 hour
            
            if not access_token:
                raise ValueError("No access token found in response")
            if not refresh_token:
                print("Warning: No refresh token provided by API")
            
            # Calculate expiration time
            expires_at = time.time() + expires_in
            
            self.token_data = TokenData(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_at=expires_at
            )
            
            print(f"Authentication successful. Token expires in {expires_in} seconds")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Authentication failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response: {e.response.status_code} - {e.response.text}")
            return False
        except (KeyError, ValueError) as e:
            print(f"Failed to parse authentication response: {e}")
            return False
    
    def _refresh_token(self) -> bool:
        """Refresh access token using refresh token"""
        if not self.token_data or not self.token_data.refresh_token:
            print("No refresh token available, performing fresh authentication")
            return self.authenticate()
        
        try:
            refresh_payload = {
                "refresh_token": self.token_data.refresh_token
            }
            
            response = self.session.post(
                self.refresh_url,
                json=refresh_payload,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Extract new tokens
            access_token = data.get('access_token') or data.get('token') or data.get('jwt')
            refresh_token = data.get('refresh_token') or self.token_data.refresh_token
            expires_in = data.get('expires_in', 3600)
            
            if not access_token:
                raise ValueError("No access token in refresh response")
            
            # Update token data
            self.token_data.access_token = access_token
            self.token_data.refresh_token = refresh_token
            self.token_data.expires_at = time.time() + expires_in
            
            print(f"Token refreshed successfully. New token expires in {expires_in} seconds")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Token refresh failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                status_code = e.response.status_code
                if status_code == 401:  # Refresh token expired
                    print("Refresh token expired, performing fresh authentication")
                    return self.authenticate()
                print(f"Response: {status_code} - {e.response.text}")
            return False
    
    def _is_token_expired(self) -> bool:
        """Check if access token is expired or about to expire"""
        if not self.token_data:
            return True
        
        # Refresh if token expires in less than 60 seconds
        return time.time() > (self.token_data.expires_at - 60)
    
    def get_valid_token(self) -> Optional[str]:
        """Get a valid access token, refreshing if necessary"""
        if not self.token_data or self._is_token_expired():
            if not self._refresh_token():
                return None
        return self.token_data.access_token
    
    def get_data(self, url: str, params: Optional[Dict] = None, 
                headers: Optional[Dict] = None, max_retries: int = 2) -> Optional[Dict[str, Any]]:
        """
        Make authenticated GET request
        
        Args:
            url: API endpoint URL
            params: Query parameters (optional)
            headers: Additional headers (optional)
            max_retries: Maximum number of retries on auth failure
            
        Returns:
            Response JSON data or None if request failed
        """
        for attempt in range(max_retries + 1):
            # Get valid token
            token = self.get_valid_token()
            if not token:
                print(f"Failed to obtain valid token (attempt {attempt + 1}/{max_retries + 1})")
                continue
            
            # Prepare headers
            request_headers = {
                "Authorization": f"{self.token_data.token_type} {token}",
                "Content-Type": "application/json"
            }
            if headers:
                request_headers.update(headers)
            
            try:
                response = self.session.get(
                    url,
                    headers=request_headers,
                    params=params,
                    timeout=30
                )
                
                # If unauthorized, refresh token and retry
                if response.status_code == 401 and attempt < max_retries:
                    print(f"Request unauthorized, refreshing token (attempt {attempt + 1})")
                    self._refresh_token()
                    continue
                
                response.raise_for_status()
                
                # Try to parse JSON response
                try:
                    return response.json()
                except json.JSONDecodeError:
                    # If response is not JSON, return text
                    return {"text": response.text}
                
            except requests.exceptions.RequestException as e:
                print(f"GET request failed: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Response: {e.response.status_code} - {e.response.text}")
                
                # On connection errors, don't retry if we're out of attempts
                if attempt == max_retries:
                    break
        
        print(f"Failed to get data from {url} after {max_retries + 1} attempts")
        return None
    
    def post_data(self, url: str, data: Optional[Dict] = None, 
                 json_data: Optional[Dict] = None, headers: Optional[Dict] = None,
                 max_retries: int = 2) -> Optional[Dict[str, Any]]:
        """
        Make authenticated POST request
        
        Args:
            url: API endpoint URL
            data: Form data (optional)
            json_data: JSON data (optional)
            headers: Additional headers (optional)
            max_retries: Maximum number of retries on auth failure
            
        Returns:
            Response JSON data or None if request failed
        """
        for attempt in range(max_retries + 1):
            token = self.get_valid_token()
            if not token:
                print(f"Failed to obtain valid token (attempt {attempt + 1}/{max_retries + 1})")
                continue
            
            request_headers = {
                "Authorization": f"{self.token_data.token_type} {token}",
                "Content-Type": "application/json"
            }
            if headers:
                request_headers.update(headers)
            
            try:
                if json_data:
                    response = self.session.post(
                        url,
                        headers=request_headers,
                        json=json_data,
                        timeout=30
                    )
                else:
                    response = self.session.post(
                        url,
                        headers=request_headers,
                        data=data,
                        timeout=30
                    )
                
                if response.status_code == 401 and attempt < max_retries:
                    print(f"Request unauthorized, refreshing token (attempt {attempt + 1})")
                    self._refresh_token()
                    continue
                
                response.raise_for_status()
                
                try:
                    return response.json()
                except json.JSONDecodeError:
                    return {"text": response.text}
                
            except requests.exceptions.RequestException as e:
                print(f"POST request failed: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Response: {e.response.status_code} - {e.response.text}")
                
                if attempt == max_retries:
                    break
        
        print(f"Failed to post data to {url} after {max_retries + 1} attempts")
        return None
    
    def logout(self) -> None:
        """Clear token data and close session"""
        self.token_data = None
        self.session.close()
        print("Logged out successfully")
    
    def get_token_info(self) -> Dict[str, Any]:
        """Get information about current token status"""
        if not self.token_data:
            return {"status": "not_authenticated"}
        
        time_remaining = self.token_data.expires_at - time.time()
        return {
            "status": "authenticated",
            "token_type": self.token_data.token_type,
            "expires_in": max(0, int(time_remaining)),
            "is_expired": time_remaining <= 0,
            "has_refresh_token": bool(self.token_data.refresh_token)
        }
    
    def __del__(self):
        """Cleanup on object destruction"""
        self.session.close()

# Configuration
AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8000/api/token/")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api")
API_USERNAME = os.getenv("API_USERNAME")
API_PASSWORD = os.getenv("API_PASSWORD")

def main():
    # Initialize the auth manager
    auth = JWTAuth(
        auth_url=AUTH_URL,
        username=API_USERNAME,
        password=API_PASSWORD
    )
    
    # Authenticate initially
    if not auth.authenticate():
        print("Failed to authenticate. Exiting.")
        return
    
    # Get token info
    print("Token Info:", auth.get_token_info())
    
    # Example 1: Get data from a protected endpoint
    data_url = f"{API_BASE_URL}/clientes/2/"
    data = auth.get_data(data_url)
    print(data)
    

if __name__ == "__main__":
    main()