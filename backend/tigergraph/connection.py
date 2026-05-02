import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

try:
    import pyTigerGraph as tg
except ImportError:
    tg = None
    print("WARNING: pyTigerGraph not installed. Run: pip install pyTigerGraph")

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class TigerGraphConnection:
    """Singleton wrapper for pyTigerGraph connection"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TigerGraphConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the connection to TigerGraph Cloud"""
        self.host = os.getenv("TIGERGRAPH_URL")
        self.graphname = os.getenv("TIGERGRAPH_GRAPHNAME", "MyGraph")
        self.username = os.getenv("TIGERGRAPH_USERNAME", "tigergraph")
        self.password = os.getenv("TIGERGRAPH_PASSWORD")
        
        self.conn = None
        self.is_connected = False
        
        if not all([self.host, self.password]):
            logger.warning("TigerGraph credentials missing from environment. Graph features will be disabled.")
            return
            
        if not tg:
            logger.error("pyTigerGraph module missing.")
            return
            
        try:
            self.conn = tg.TigerGraphConnection(
                host=self.host,
                graphname=self.graphname,
                username=self.username,
                password=self.password
            )
            
            # Authenticate and get token
            self.conn.getToken(self.conn.createSecret())
            self.is_connected = True
            logger.info(f"Successfully connected to TigerGraph Cloud: {self.host} (Graph: {self.graphname})")
            
        except Exception as e:
            logger.error(f"Failed to connect to TigerGraph: {str(e)}")
            self.is_connected = False

    def get_connection(self):
        """Returns the active pyTigerGraph connection object"""
        if not self.is_connected:
            # Try to reconnect if not connected
            self._initialize()
        return self.conn

    def test_connection(self) -> bool:
        """Ping the database to test connection"""
        if not self.is_connected or not self.conn:
            return False
        try:
            return self.conn.ping()
        except Exception:
            return False

# Export a single global instance
tg_conn = TigerGraphConnection()
