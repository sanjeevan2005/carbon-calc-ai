import aiosqlite
import json
import base64
import re
from datetime import datetime
from typing import Optional, Any, List, Set
from google.adk.memory import BaseMemoryService
from google.adk.memory.base_memory_service import SearchMemoryResponse
from google.adk.memory.memory_entry import MemoryEntry
from google.adk.sessions import Session
from google.genai import types


def _serialize_for_json(obj: Any) -> Any:
    """
    Recursively serialize objects to be JSON-compatible.
    Converts bytes to base64 strings and handles other non-serializable types.
    """
    if isinstance(obj, bytes):
        return base64.b64encode(obj).decode('utf-8')
    elif isinstance(obj, dict):
        return {k: _serialize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [_serialize_for_json(item) for item in obj]
    elif hasattr(obj, 'model_dump'):
        # Pydantic models
        return _serialize_for_json(obj.model_dump())
    elif hasattr(obj, '__dict__'):
        # Regular objects
        return _serialize_for_json(obj.__dict__)
    elif isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    else:
        # Fallback: convert to string
        return str(obj)


def _user_key(app_name: str, user_id: str) -> str:
    """Create a user key from app_name and user_id."""
    return f'{app_name}/{user_id}'


def _extract_words_lower(text: str) -> Set[str]:
    """Extracts words from a string and converts them to lowercase."""
    return set([word.lower() for word in re.findall(r'[A-Za-z]+', text)])


def _format_timestamp(timestamp: float) -> str:
    """Formats the timestamp of the memory entry."""
    return datetime.fromtimestamp(timestamp).isoformat()


class SqliteMemoryService(BaseMemoryService):
    """
    SQLite-based memory service that persists memory entries to a SQLite database.
    """
    
    def __init__(self, db_path: str):
        """
        Initialize the SQLite memory service.
        
        Parameters
        ----------
        db_path : str
            Path to the SQLite database file.
        """
        self.db_path = db_path
        self._initialized = False
    
    async def _ensure_initialized(self):
        """Create the memory table if it doesn't exist."""
        if self._initialized:
            return
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS memory_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    session_data TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_app_user 
                ON memory_entries(app_name, user_id)
            """)
            await db.commit()
        
        self._initialized = True
    
    async def add_session_to_memory(self, session: Session) -> None:
        """
        Add a session to memory storage.
        
        Parameters
        ----------
        session : Session
            The session to store in memory.
        """
        await self._ensure_initialized()
        
        # Serialize session data
        # Session object uses 'id' not 'session_id'
        session_id = session.id if hasattr(session, 'id') else getattr(session, 'session_id', 'unknown')
        
        # Serialize events - handle bytes and other non-serializable types
        events = []
        for event in getattr(session, 'events', []):
            if hasattr(event, 'model_dump'):
                try:
                    events.append(_serialize_for_json(event.model_dump()))
                except Exception:
                    events.append(_serialize_for_json(event))
            else:
                events.append(_serialize_for_json(event))
        
        # Serialize state - handle bytes and other non-serializable types
        state = {}
        if hasattr(session, 'state'):
            if hasattr(session.state, 'model_dump'):
                try:
                    state = _serialize_for_json(session.state.model_dump())
                except Exception:
                    state = _serialize_for_json(session.state)
            elif hasattr(session.state, '__dict__'):
                state = _serialize_for_json(session.state.__dict__)
            else:
                state = _serialize_for_json(session.state)
        
        session_data = {
            "session_id": session_id,
            "app_name": session.app_name,
            "user_id": session.user_id,
            "events": events,
            "state": state,
        }
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO memory_entries (app_name, user_id, session_id, session_data)
                VALUES (?, ?, ?, ?)
            """, (
                session.app_name,
                session.user_id,
                session_id,
                json.dumps(session_data)
            ))
            await db.commit()
    
    async def search_memory(
        self, 
        *, 
        app_name: str, 
        user_id: str, 
        query: str
    ) -> SearchMemoryResponse:
        """
        Search memory entries for a given query.
        Implementation follows the same pattern as InMemoryMemoryService.
        
        Parameters
        ----------
        app_name : str
            Application name to filter by.
        user_id : str
            User ID to filter by.
        query : str
            Search query string.
        
        Returns
        -------
        SearchMemoryResponse
            Response containing matching memory entries.
        """
        await self._ensure_initialized()
        
        user_key = _user_key(app_name, user_id)
        words_in_query = _extract_words_lower(query)
        response = SearchMemoryResponse()
        
        # Load all sessions for this user from database
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("""
                SELECT session_data, created_at
                FROM memory_entries 
                WHERE app_name = ? AND user_id = ?
                ORDER BY created_at DESC
            """, (app_name, user_id)) as cursor:
                rows = await cursor.fetchall()
                
                for row in rows:
                    session_data_str, created_at = row
                    session_data = json.loads(session_data_str)
                    events = session_data.get("events", [])
                    
                    # Process each event in the session
                    for event_data in events:
                        if not isinstance(event_data, dict):
                            continue
                        
                        # Reconstruct event content from stored data
                        content_dict = event_data.get("content", {})
                        if not content_dict:
                            continue
                        
                        # Extract parts from content
                        parts_list = content_dict.get("parts", [])
                        if not parts_list:
                            continue
                        
                        # Extract text from parts
                        event_text_parts = []
                        event_content_parts = []
                        for part_data in parts_list:
                            if isinstance(part_data, dict):
                                if "text" in part_data and part_data["text"]:
                                    text = part_data["text"]
                                    event_text_parts.append(text)
                                    # Reconstruct Part object for content
                                    event_content_parts.append(types.Part(text=text))
                        
                        if not event_text_parts:
                            continue
                        
                        # Extract words from event text (same as InMemoryMemoryService)
                        words_in_event = _extract_words_lower(' '.join(event_text_parts))
                        if not words_in_event:
                            continue
                        
                        # Check if any query word appears in event words
                        if any(query_word in words_in_event for query_word in words_in_query):
                            # Reconstruct Content object
                            # Get role from event data or content dict
                            event_role = event_data.get("role") or content_dict.get("role") or "user"
                            event_content = types.Content(
                                role=event_role,
                                parts=event_content_parts
                            )
                            
                            # Get author and timestamp
                            author = event_data.get("author", "user")
                            timestamp = event_data.get("timestamp")
                            
                            # If event doesn't have timestamp, use session created_at
                            if timestamp is None:
                                if created_at:
                                    try:
                                        # created_at might be a string (ISO format) or float (timestamp)
                                        if isinstance(created_at, str):
                                            timestamp = datetime.fromisoformat(created_at.replace('Z', '+00:00')).timestamp()
                                        elif isinstance(created_at, (int, float)):
                                            timestamp = float(created_at)
                                        else:
                                            timestamp = None
                                    except:
                                        timestamp = None
                            
                            # Format timestamp for MemoryEntry
                            formatted_timestamp = ""
                            if timestamp:
                                try:
                                    formatted_timestamp = _format_timestamp(timestamp)
                                except:
                                    formatted_timestamp = ""
                            
                            # Create MemoryEntry (same as InMemoryMemoryService)
                            response.memories.append(
                                MemoryEntry(
                                    content=event_content,
                                    author=author,
                                    timestamp=formatted_timestamp,
                                )
                            )
        
        return response
    
    async def get_recent_memories(
        self,
        *,
        app_name: str,
        user_id: str,
        limit: int = 5
    ) -> List[dict]:
        """
        Get recent memory entries for a user (for loading past conversations).
        
        Parameters
        ----------
        app_name : str
            Application name to filter by.
        user_id : str
            User ID to filter by.
        limit : int
            Maximum number of recent entries to return.
        
        Returns
        -------
        List[dict]
            List of recent session data dictionaries.
        """
        await self._ensure_initialized()
        
        recent_sessions = []
        
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("""
                SELECT session_data, created_at, session_id
                FROM memory_entries 
                WHERE app_name = ? AND user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (app_name, user_id, limit)) as cursor:
                rows = await cursor.fetchall()
                
                for row in rows:
                    session_data_str, created_at, session_id = row
                    session_data = json.loads(session_data_str)
                    session_data["_created_at"] = created_at
                    session_data["_session_id"] = session_id
                    recent_sessions.append(session_data)
        
        return recent_sessions

