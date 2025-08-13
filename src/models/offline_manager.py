"""
Module for handling offline functionality and local data caching.

This enables the application to work even when internet connectivity is limited,
addressing the hackathon requirement for users with low digital access.
"""

import os
import json
import sqlite3
import pickle
from datetime import datetime
from typing import Dict, Any, List, Optional

# Directory for storing offline data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OFFLINE_DIR = os.path.join(BASE_DIR, 'offline_data')
DB_PATH = os.path.join(OFFLINE_DIR, 'local_cache.db')

# Ensure offline directory exists
os.makedirs(OFFLINE_DIR, exist_ok=True)

def init_local_db():
    """Initialize the local SQLite database for caching"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables for query cache and response history
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS query_cache (
        query_hash TEXT PRIMARY KEY,
        query TEXT,
        response TEXT,
        timestamp TEXT
    )
    ''')
    
    # Create table for user history (for personalization)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_history (
        session_id TEXT,
        query TEXT,
        crop TEXT,
        location TEXT,
        timestamp TEXT
    )
    ''')
    
    # Create table for locally stored data sources
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS data_sources (
        name TEXT PRIMARY KEY,
        data BLOB,
        last_updated TEXT
    )
    ''')
    
    conn.commit()
    conn.close()

def cache_query_response(query: str, response: str):
    """Cache a query and its response for offline use"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Simple hash function for query lookup
    query_hash = str(hash(query))
    timestamp = datetime.now().isoformat()
    
    cursor.execute(
        "INSERT OR REPLACE INTO query_cache VALUES (?, ?, ?, ?)",
        (query_hash, query, response, timestamp)
    )
    
    conn.commit()
    conn.close()

def get_cached_response(query: str) -> Optional[str]:
    """Retrieve a cached response for a query if available"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    query_hash = str(hash(query))
    cursor.execute("SELECT response FROM query_cache WHERE query_hash = ?", (query_hash,))
    result = cursor.fetchone()
    
    conn.close()
    
    if result:
        return result[0]
    return None

def store_local_dataset(name: str, data: Any):
    """Store a dataset locally for offline use"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Serialize the data (could be dict, DataFrame, etc.)
    serialized_data = pickle.dumps(data)
    timestamp = datetime.now().isoformat()
    
    cursor.execute(
        "INSERT OR REPLACE INTO data_sources VALUES (?, ?, ?)",
        (name, serialized_data, timestamp)
    )
    
    conn.commit()
    conn.close()

def get_local_dataset(name: str) -> Optional[Any]:
    """Retrieve a locally stored dataset"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT data FROM data_sources WHERE name = ?", (name,))
    result = cursor.fetchone()
    
    conn.close()
    
    if result:
        return pickle.loads(result[0])
    return None

def add_to_user_history(session_id: str, query: str, crop: Optional[str] = None, location: Optional[str] = None):
    """Store user interaction history for personalization"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    
    cursor.execute(
        "INSERT INTO user_history VALUES (?, ?, ?, ?, ?)",
        (session_id, query, crop or "", location or "", timestamp)
    )
    
    conn.commit()
    conn.close()

def get_user_history(session_id: str, limit: int = 10) -> List[Dict]:
    """Get recent user history for a session"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM user_history WHERE session_id = ? ORDER BY timestamp DESC LIMIT ?",
        (session_id, limit)
    )
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return results

# Initialize the database when the module is imported
init_local_db()
