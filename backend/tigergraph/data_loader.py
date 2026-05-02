import os
import sys
import json
import logging
import time

# Add the parent directory to the path so we can import backend modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from backend.tigergraph.connection import tg_conn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_data_to_tigergraph(json_file_path):
    """
    Load data from large_crs_corpus.json into the custom TigerGraph schema.
    Schema maps to:
      Vertices: Accident, Location, Station, StationName, Code
      Edges: occurred_at, located_in, has_name, has_code
    """
    conn = tg_conn.get_connection()
    if not conn:
        logger.error("No TigerGraph connection available. Please check .env credentials.")
        return

    logger.info(f"Loading data from {json_file_path}")
    
    try:
        with open(json_file_path, 'r') as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Failed to read JSON: {e}")
        return

    logger.info(f"Found {len(data)} records. Beginning ingestion...")

    # We will upload in batches of 500 to avoid overloading the REST endpoint
    batch_size = 500
    
    # Temporary lists to hold vertices and edges
    vertices = {
        "Accident": {},
        "Location": {},
        "Station": {},
        "StationName": {},
        "Code": {}
    }
    
    edges = {
        "occurred_at": {},
        "located_in": {},
        "has_name": {},
        "has_code": {}
    }

    # Process all data into dictionaries
    for i, record in enumerate(data):
        acc_id = record['accident_id']
        station_name = record['station']
        
        # Create a unique location ID (e.g., Lat/Lng combo or just station name)
        loc_id = f"LOC_{station_name.replace(' ', '_').upper()}"
        st_id = f"ST_{station_name.replace(' ', '_').upper()}"
        code_id = f"CODE_{station_name[:4].upper()}" # Mock code

        # --- Vertices ---
        # Note: We just pass empty dicts if the vertex has no other attributes defined yet
        vertices["Accident"][acc_id] = {"deaths": record.get('deaths', 0), "date": record.get('date', "")}
        vertices["Location"][loc_id] = {"lat": record.get('lat', 0.0), "lng": record.get('lng', 0.0)}
        vertices["Station"][st_id] = {}
        vertices["StationName"][station_name] = {}
        vertices["Code"][code_id] = {}

        # --- Edges ---
        # Source ID -> { Target ID -> { edge attributes } }
        if acc_id not in edges["occurred_at"]: edges["occurred_at"][acc_id] = {}
        edges["occurred_at"][acc_id][loc_id] = {}

        if loc_id not in edges["located_in"]: edges["located_in"][loc_id] = {}
        edges["located_in"][loc_id][st_id] = {}

        if st_id not in edges["has_name"]: edges["has_name"][st_id] = {}
        edges["has_name"][st_id][station_name] = {}

        if st_id not in edges["has_code"]: edges["has_code"][st_id] = {}
        edges["has_code"][st_id][code_id] = {}

    logger.info("Data processed into graph structures. Uploading Vertices...")
    
    # Upload Vertices
    for v_type, v_data in vertices.items():
        if v_data:
            # Upsert in bulk (pyTigerGraph accepts dict mapping Vertex ID to Attributes Dict)
            # Currently pyTigerGraph upsertVertexDataFrame is preferred, but upsertVertices works too
            # We'll convert to a format upsertVertices expects: dataframe
            import pandas as pd
            
            df = pd.DataFrame.from_dict(v_data, orient='index')
            df.index.name = 'id'
            df.reset_index(inplace=True)
            
            try:
                res = conn.upsertVertexDataFrame(df=df, vertexType=v_type, v_id='id')
                logger.info(f"Uploaded {res} {v_type} vertices")
            except Exception as e:
                logger.warning(f"Failed to upload {v_type} vertices (might be schema mismatch). Error: {e}")

    logger.info("Uploading Edges...")
    
    # Upload Edges
    for e_type, e_data in edges.items():
        if e_data:
            # Flatten edge dictionary into DataFrame
            edge_list = []
            for src, targets in e_data.items():
                for tgt, attrs in targets.items():
                    row = {'source': src, 'target': tgt}
                    row.update(attrs)
                    edge_list.append(row)
            
            import pandas as pd
            df = pd.DataFrame(edge_list)
            
            try:
                res = conn.upsertEdgeDataFrame(df=df, sourceVertexType=None, edgeType=e_type, targetVertexType=None, from_id='source', to_id='target')
                logger.info(f"Uploaded {res} {e_type} edges")
            except Exception as e:
                logger.warning(f"Failed to upload {e_type} edges. Error: {e}")

    logger.info("Ingestion complete!")

if __name__ == "__main__":
    corpus_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../large_crs_corpus.json'))
    load_data_to_tigergraph(corpus_path)
