import sys
import os

# Ensure the current directory is in python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import config
from utils.logger import logger

def main():
    logger.info("LLM Func Trainer - Core Engine Initialization")
    logger.info(f"Project Root: {config.project_root}")
    logger.info(f"Model Name: {config.model_name}")
    logger.info(f"Output Directory: {config.output_dir}")
    logger.info("Configuration loaded successfully.")

if __name__ == "__main__":
    main()

