import os
from datetime import datetime
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "resume_analyzer_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "analyses")

client = MongoClient(MONGODB_URL)
db = client[DATABASE_NAME]
analysis_collection: Collection = db[COLLECTION_NAME]


def save_analysis(data: dict[str, Any]) -> str:
    """Insert one analysis document and return inserted ID as a string."""
    data["created_at"] = datetime.utcnow()
    result = analysis_collection.insert_one(data)
    return str(result.inserted_id)
