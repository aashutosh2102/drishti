import os
import sys
import logging
import subprocess

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def run_script(script_path):
    """Utility to run a python script and capture output"""
    logger.info(f"--- Running {os.path.basename(script_path)} ---")
    try:
        subprocess.run([sys.executable, script_path], check=True)
        logger.info(f"--- Successfully completed {os.path.basename(script_path)} ---\n")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"--- Failed to run {os.path.basename(script_path)}: {e} ---\n")
        return False

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    
    # 1. Check if .env exists
    if not os.path.exists(os.path.join(root_dir, '.env')):
        logger.error("No .env file found! Please copy .env.example to .env and fill in your TigerGraph credentials before running this setup.")
        sys.exit(1)
        
    logger.info("Initializing DRISHTI TigerGraph Backend Setup...")

    # 2. Generate corpus if missing
    corpus_path = os.path.join(root_dir, 'large_crs_corpus.json')
    if not os.path.exists(corpus_path):
        logger.info("large_crs_corpus.json not found. Generating 2-million token dataset...")
        success = run_script(os.path.join(root_dir, 'generate_large_corpus.py'))
        if not success: sys.exit(1)
    else:
        logger.info("large_crs_corpus.json already exists. Skipping generation.")

    # 3. Build Schema
    logger.info("Building TigerGraph Schema...")
    success = run_script(os.path.join(root_dir, 'backend', 'tigergraph', 'schema_builder.py'))
    if not success: 
        logger.warning("Schema creation script failed. If the schema already exists, this is fine to ignore. Otherwise, check credentials.")

    # 4. Load Data
    logger.info("Loading Data into TigerGraph...")
    success = run_script(os.path.join(root_dir, 'backend', 'tigergraph', 'data_loader.py'))
    if not success: sys.exit(1)
    
    logger.info("=========================================================")
    logger.info("✅ TIGERGRAPH SETUP COMPLETE!")
    logger.info("Your local DRISHTI backend is now connected and populated.")
    logger.info("=========================================================")

if __name__ == "__main__":
    main()
