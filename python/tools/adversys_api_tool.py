"""
CUSTOM ADDITION: Adversys API Client Tool
=========================================
This file is a custom addition to Delta for Adversys Core integration.
It provides a base tool for making authenticated API calls to Adversys Core.

This is NOT part of the upstream Delta codebase.
"""
import os
import time
import requests
import urllib3
from typing import Optional, Dict, Any
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.helpers.errors import handle_error
from python.helpers import dotenv

# Disable warnings for insecure requests
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Monkeypatch urllib3 to handle hostname mismatch for 'gateway' service
# This is a robust way to bypass the hostname mismatch error when using self-signed certs
try:
    import urllib3.connection
    _original_match_hostname = urllib3.connection.match_hostname
    def _patched_match_hostname(cert, asserted_hostname):
        if asserted_hostname == 'gateway':
            return
        return _original_match_hostname(cert, asserted_hostname)
    urllib3.connection.match_hostname = _patched_match_hostname
except:
    pass

class AdversysAPIClient:
    """Client for communicating with the Adversys API service"""
    
    def __init__(self):
        """Initialize API client with configuration from environment variables"""
        # Get API URL from environment (default to localhost)
        self.base_url = (
            dotenv.get_dotenv_value("ADVERSYS_API_URL") or 
            os.getenv("ADVERSYS_API_URL") or 
            "http://127.0.0.1:8000"
        )
        
        # Remove trailing slash
        self.base_url = self.base_url.rstrip('/')
        
        # Get authentication credentials
        # For Agent Delta, prefer agent-delta username if available
        self.api_username = (
            dotenv.get_dotenv_value("ADVERSYS_API_USERNAME") or 
            os.getenv("ADVERSYS_API_USERNAME") or
            dotenv.get_dotenv_value("AGENT_DELTA_USERNAME") or
            os.getenv("AGENT_DELTA_USERNAME") or
            "agent-delta"  # Default to agent-delta for Agent Security operations
        )
        self.api_password = (
            dotenv.get_dotenv_value("ADVERSYS_API_PASSWORD") or 
            os.getenv("ADVERSYS_API_PASSWORD") or
            dotenv.get_dotenv_value("AGENT_DELTA_PASSWORD") or
            os.getenv("AGENT_DELTA_PASSWORD") or
            ""  # Must be set via environment variable
        )
        
        # Default timeout for requests (in seconds)
        self.timeout = 30
        
        # SSL verification - use CA bundle if provided (for self-signed certs)
        self.verify_ssl = True
        ca_bundle = (
            dotenv.get_dotenv_value("REQUESTS_CA_BUNDLE") or 
            os.getenv("REQUESTS_CA_BUNDLE") or
            dotenv.get_dotenv_value("SSL_CERT_FILE") or
            os.getenv("SSL_CERT_FILE")
        )
        if ca_bundle:
            if os.path.exists(ca_bundle):
                self.verify_ssl = ca_bundle
                # CA bundle includes system CAs + self-signed Adversys cert
            else:
                PrintStyle().warning(f"CA bundle file specified but not found: {ca_bundle}. SSL verification may fail for self-signed certificates.")
        elif os.getenv("REQUESTS_CA_BUNDLE") == "" or os.getenv("SSL_CERT_FILE") == "":
            # Explicitly disabled
            self.verify_ssl = False
        
        # For internal gateway connections with hostname mismatches, disable SSL verification
        # This handles cases where the certificate doesn't match the hostname (e.g., "gateway" vs certificate CN)
        is_gateway_https = "gateway" in self.base_url.lower() and self.base_url.startswith("https://")
        if is_gateway_https:
            # Disable SSL verification for internal gateway to handle hostname mismatch
            self.verify_ssl = False
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # Session for cookie-based auth
        self.session = requests.Session()
        self.session.trust_env = False # IMPORTANT: Do not let env vars override our verify=False setting
        
        # For internal gateway connections, hostname mismatch is expected.
        self._is_gateway_https = "gateway" in self.base_url.lower() and self.base_url.startswith("https://")
        
        if self._is_gateway_https:
            self.verify_ssl = False
            # Disable warnings
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        self.session.verify = self.verify_ssl
        self.csrf_token: Optional[str] = None
        self.auth_backoff_until = 0.0
    
    def _ensure_session(self) -> bool:
        """Ensure we have a valid session cookie by logging in if needed."""
        if not self.api_username or not self.api_password:
            PrintStyle().error(f"Missing authentication credentials: username={bool(self.api_username)}, password={bool(self.api_password)}")
            PrintStyle().error(f"API URL: {self.base_url}")
            return False
        
        # Check if we have a session cookie - if it exists, assume it's valid
        # Only login if we don't have a cookie or if we're not in backoff
        # This prevents rate limiting from excessive login attempts
        session_cookie = self.session.cookies.get("adversys_session")
        if session_cookie:
            # We have a session cookie - assume it's valid
            # If it's expired, we'll get a 401 and can retry then (handled in request method)
            if not self.csrf_token:
                self.csrf_token = self.session.cookies.get("adversys_csrf")
            import sys
            print(f"[AUTH DEBUG] Using existing session cookie", file=sys.stderr)
            return True
        
        # No session cookie - need to login
        if time.time() < self.auth_backoff_until:
            import sys
            print(f"[AUTH DEBUG] In backoff period until {self.auth_backoff_until}", file=sys.stderr)
            return False

        # Comprehensive list of environment variables
        ca_env_vars = ['REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE', 'SSL_CERT_FILE', 'SSL_CERT_DIR']

        try:
            login_url = f"{self.base_url}/api/v1/auth/login"
            
            # Temporary environment variable fix for login as well
            old_env = {var: os.environ.get(var) for var in ca_env_vars}
            if self._is_gateway_https:
                for var in ca_env_vars:
                    if var in os.environ:
                        del os.environ[var]
            
            try:
                resp = self.session.post(
                    login_url,
                    json={"username": self.api_username, "password": self.api_password},
                    timeout=self.timeout,
                    verify=False if self._is_gateway_https else self.verify_ssl,
                )
            finally:
                for var, value in old_env.items():
                    if value is not None:
                        os.environ[var] = value

            if resp.status_code == 429:
                # Rate limited - back off for longer to avoid hitting limit again
                self.auth_backoff_until = time.time() + 300  # 5 minutes (matches API rate limit window)
                PrintStyle().error("Auth rate-limited (429). Backing off for 5 minutes before retrying.")
                return False
            if resp.status_code != 200:
                import sys
                print(f"[AUTH ERROR] Login failed with status {resp.status_code}", file=sys.stderr)
                print(f"[AUTH ERROR] Response: {resp.text[:200] if resp.text else 'No response body'}", file=sys.stderr)
                print(f"[AUTH ERROR] Login URL: {login_url}", file=sys.stderr)
                print(f"[AUTH ERROR] Username: {self.api_username}", file=sys.stderr)
                PrintStyle().error(f"Login failed with status {resp.status_code}")
                PrintStyle().error(f"Response: {resp.text[:200] if resp.text else 'No response body'}")
                return False
            resp.raise_for_status()
            # Clear any old cookies first to ensure fresh session
            self.session.cookies.clear()
            # Get new cookies from login response
            self.csrf_token = resp.cookies.get("adversys_csrf")
            session_cookie = resp.cookies.get("adversys_session")
            # Update session with new cookies from response
            self.session.cookies.update(resp.cookies)
            import sys
            print(f"[AUTH SUCCESS] Authenticated as {self.api_username}", file=sys.stderr)
            print(f"[AUTH SUCCESS] Session cookie set: {bool(session_cookie)}, CSRF token: {bool(self.csrf_token)}", file=sys.stderr)
            PrintStyle().info(f"Successfully authenticated as {self.api_username}")
            return True
        except requests.RequestException as e:
            # Back off for 30 seconds on other errors
            self.auth_backoff_until = time.time() + 30
            error_detail = f"Failed to authenticate with Adversys API: {e}"
            if hasattr(e, 'response') and e.response is not None:
                error_detail += f" (Status: {e.response.status_code})"
                try:
                    error_detail += f" - {e.response.text[:200]}"
                except:
                    pass
            import sys
            print(f"[AUTH ERROR] {error_detail}", file=sys.stderr)
            print(f"[AUTH ERROR] Login URL: {login_url}", file=sys.stderr)
            print(f"[AUTH ERROR] Username: {self.api_username}", file=sys.stderr)
            PrintStyle().error(error_detail)
            PrintStyle().error(f"Login URL: {login_url}")
            PrintStyle().error(f"Username: {self.api_username}")
            return False
    
    def request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict] = None,
        params: Optional[Dict] = None,
    ) -> requests.Response:
        """
        Make an authenticated API request
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint (e.g., "/api/v1/targets")
            json_data: JSON data for request body
            params: Query parameters
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        # Ensure we have a valid session before making the request
        import sys
        print(f"[AUTH DEBUG] Ensuring session before {method} {endpoint}", file=sys.stderr)
        print(f"[AUTH DEBUG] Base URL: {self.base_url}, Username: {self.api_username}", file=sys.stderr)
        auth_result = self._ensure_session()
        if not auth_result:
            # If authentication failed, return a 401 response immediately
            from requests import Response
            fake_resp = Response()
            fake_resp.status_code = 401
            fake_resp._content = b'{"detail":"Not authenticated - failed to establish session"}'
            # Log to stderr so it shows in container logs
            import sys
            print(f"[AUTH ERROR] Authentication failed before making request to {endpoint}", file=sys.stderr)
            print(f"[AUTH ERROR] Base URL: {self.base_url}, Username: {self.api_username}, Password set: {bool(self.api_password)}", file=sys.stderr)
            PrintStyle().error(f"Authentication failed before making request to {endpoint}")
            PrintStyle().error(f"Base URL: {self.base_url}, Username: {self.api_username}, Password set: {bool(self.api_password)}")
            return fake_resp
        print(f"[AUTH DEBUG] Session established successfully, making request", file=sys.stderr)
        headers = {"Content-Type": "application/json"}
        if method.upper() in ("POST", "PUT", "PATCH", "DELETE"):
            if not self.csrf_token:
                self.csrf_token = self.session.cookies.get("adversys_csrf")
            if self.csrf_token:
                headers["X-CSRF-Token"] = self.csrf_token
        
        # Comprehensive list of environment variables that can override verify=False
        ca_env_vars = ['REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE', 'SSL_CERT_FILE', 'SSL_CERT_DIR']
        
        try:
            # Ensure verify setting is passed explicitly
            v = False if self._is_gateway_https else self.verify_ssl
            
            # Save and clear environment variables
            old_env = {var: os.environ.get(var) for var in ca_env_vars}
            if self._is_gateway_https:
                for var in ca_env_vars:
                    if var in os.environ:
                        del os.environ[var]
            
            try:
                resp = self.session.request(
                    method=method,
                    url=url,
                    json=json_data,
                    params=params,
                    headers=headers,
                    timeout=self.timeout,
                    verify=v,
                )
            finally:
                # Restore environment variables
                for var, value in old_env.items():
                    if value is not None:
                        os.environ[var] = value

            if resp.status_code == 401:
                # Retry once after re-auth - clear cookies and force re-login
                # Only retry if we're not rate-limited
                if time.time() >= self.auth_backoff_until:
                    PrintStyle().warning("Received 401, attempting to re-authenticate...")
                    self.session.cookies.clear()
                    self.csrf_token = None
                    if self._ensure_session():
                        PrintStyle().info("Re-authentication successful, retrying request...")
                        # Update CSRF token in headers for retry
                        if method.upper() in ("POST", "PUT", "PATCH", "DELETE") and self.csrf_token:
                            headers["X-CSRF-Token"] = self.csrf_token
                        
                        # Use same verify setting and environment fix for retry
                        v_retry = False if self._is_gateway_https else self.verify_ssl
                        
                        # Clear env again for retry
                        if self._is_gateway_https:
                            for var in ca_env_vars:
                                if var in os.environ:
                                    del os.environ[var]
                        
                        try:
                            resp = self.session.request(
                                method=method,
                                url=url,
                                json=json_data,
                                params=params,
                                headers=headers,
                                timeout=self.timeout,
                                verify=v_retry,
                            )
                        finally:
                            # Restore env again
                            for var, value in old_env.items():
                                if value is not None:
                                    os.environ[var] = value
                    else:
                        # Re-authentication failed - log why
                        PrintStyle().error(f"401 error on {method} {endpoint} - re-authentication failed")
                        PrintStyle().error(f"Session cookies: {dict(self.session.cookies)}")
                        PrintStyle().error(f"CSRF token: {self.csrf_token}")
                else:
                    # Rate limited - don't retry, just return the 401
                    PrintStyle().warning("Skipping 401 retry due to rate limiting backoff period.")
            return resp
        except requests.RequestException as e:
            PrintStyle().error(f"API request failed: {e}")
            raise
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> requests.Response:
        """Make a GET request"""
        return self.request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, json_data: Optional[Dict] = None) -> requests.Response:
        """Make a POST request"""
        return self.request("POST", endpoint, json_data=json_data)
    
    def put(self, endpoint: str, json_data: Optional[Dict] = None) -> requests.Response:
        """Make a PUT request"""
        return self.request("PUT", endpoint, json_data=json_data)
    
    def patch(self, endpoint: str, json_data: Optional[Dict] = None) -> requests.Response:
        """Make a PATCH request"""
        return self.request("PATCH", endpoint, json_data=json_data)
    
    def delete(self, endpoint: str) -> requests.Response:
        """Make a DELETE request"""
        return self.request("DELETE", endpoint)


class AdversysAPI(Tool):
    """Base tool for Adversys API operations"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_client = AdversysAPIClient()
    
    async def execute(self, **kwargs) -> Response:
        """Execute API operation - to be overridden by subclasses"""
        return Response(
            message="AdversysAPI base tool - this should be overridden",
            break_loop=False
        )
    
    def _handle_api_response(self, resp: requests.Response, success_message: str = "Operation completed successfully") -> Response:
        """Handle API response and return appropriate Tool Response"""
        try:
            resp.raise_for_status()
            data = resp.json() if resp.content else {}
            
            # Format response message
            if isinstance(data, dict):
                message = success_message
                if "message" in data:
                    message = data["message"]
                elif "id" in data:
                    message = f"{success_message}. ID: {data['id']}"
                
                # Include relevant data in message
                if "data" in data:
                    import json
                    message += f"\n\nDetails:\n{json.dumps(data['data'], indent=2)}"
                elif len(data) > 1:
                    import json
                    message += f"\n\nResponse:\n{json.dumps(data, indent=2)}"
            else:
                message = str(data) if data else success_message
            
            return Response(message=message, break_loop=False)
        except requests.HTTPError as e:
            error_msg = f"API request failed with status {resp.status_code}"
            if resp.content:
                try:
                    error_data = resp.json()
                    if "detail" in error_data:
                        error_msg += f": {error_data['detail']}"
                except:
                    error_msg += f": {resp.text[:200]}"
            handle_error(e)
            return Response(message=error_msg, break_loop=False)
        except Exception as e:
            handle_error(e)
            return Response(message=f"Unexpected error: {str(e)}", break_loop=False)
