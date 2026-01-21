from sentence_transformers import SentenceTransformer
import os
from app.config import config

def download_everything():
    print(f"Downloading Embedding Model: {config.EMBEDDING_MODEL}...")
    model = SentenceTransformer(config.EMBEDDING_MODEL)
    print("Model downloaded successfully.")

if __name__ == "__main__":
    download_everything()
