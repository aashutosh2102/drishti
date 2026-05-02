import os
import sys
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.tigergraph.connection import tg_conn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def build_schema():
    """
    Programmatically creates the TigerGraph schema matching the team's design.
    Vertices: Accident, Location, Station, StationName, Code
    Edges: occurred_at, located_in, has_name, has_code
    """
    conn = tg_conn.get_connection()
    if not conn:
        logger.error("No TigerGraph connection. Cannot build schema.")
        return False
        
    logger.info("Connecting to TigerGraph to build schema...")
    
    # We use GSQL to define the schema.
    # Note: We must drop all before recreating if we want a fresh start, 
    # but in production, we should handle this carefully.
    
    gsql_script = """
    USE GLOBAL
    
    // Create Vertices
    CREATE VERTEX Accident (PRIMARY_ID id STRING, deaths INT, date STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true"
    CREATE VERTEX Location (PRIMARY_ID id STRING, lat DOUBLE, lng DOUBLE) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true"
    CREATE VERTEX Station (PRIMARY_ID id STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true"
    CREATE VERTEX StationName (PRIMARY_ID id STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true"
    CREATE VERTEX Code (PRIMARY_ID id STRING) WITH STATS="OUTDEGREE_BY_EDGETYPE", PRIMARY_ID_AS_ATTRIBUTE="true"
    
    // Create Edges
    CREATE DIRECTED EDGE occurred_at (FROM Accident, TO Location) WITH REVERSE_EDGE="reverse_occurred_at"
    CREATE DIRECTED EDGE located_in (FROM Location, TO Station) WITH REVERSE_EDGE="reverse_located_in"
    CREATE DIRECTED EDGE has_name (FROM Station, TO StationName) WITH REVERSE_EDGE="reverse_has_name"
    CREATE DIRECTED EDGE has_code (FROM Station, TO Code) WITH REVERSE_EDGE="reverse_has_code"
    
    // Create Graph
    CREATE GRAPH RailwaySafetyGraph (Accident, Location, Station, StationName, Code, occurred_at, located_in, has_name, has_code)
    """
    
    logger.info("Executing GSQL schema creation script...")
    
    try:
        # tg_conn.conn.gsql allows us to run raw GSQL commands
        results = conn.gsql(gsql_script)
        logger.info(f"GSQL Response:\n{results}")
        
        # After creating a graph, we often need to refresh the connection to point to it
        logger.info("Schema created successfully!")
        return True
    except Exception as e:
        logger.error(f"Failed to create schema. It might already exist, or credentials lack admin privileges: {e}")
        return False

if __name__ == "__main__":
    build_schema()
