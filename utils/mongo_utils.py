import os
from contextlib import contextmanager
from typing import Generator, Optional

from pymongo import MongoClient
from pymongo.collection import Collection

from data_types.dto import EmissionRecord

DEFAULT_MONGODB_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "emissions"
DEFAULT_COLLECTION_NAME = "emission_records"


def _resolve_config(value: Optional[str], env_key: str, fallback: str) -> str:
    """Return the first non-empty value across direct arg, env var, and fallback."""
    return value or os.getenv(env_key) or fallback


@contextmanager
def mongo_client(uri: Optional[str] = None) -> Generator[MongoClient, None, None]:
    """
    Context manager that yields a MongoClient and ensures cleanup.

    Parameters
    ----------
    uri : Optional[str]
        MongoDB connection string. Defaults to env `MONGODB_URI` or localhost.
    """
    resolved_uri = _resolve_config(uri, "MONGODB_URI", DEFAULT_MONGODB_URI)
    client = MongoClient(resolved_uri, serverSelectionTimeoutMS=5000)
    try:
        # Trigger a server selection to fail fast if URI is invalid/unreachable.
        client.admin.command("ping")
        yield client
    finally:
        client.close()


def get_emission_collection(
    client: MongoClient,
    db_name: Optional[str] = None,
    collection_name: Optional[str] = None,
) -> Collection:
    """
    Resolve the MongoDB collection that stores emission records.

    Parameters
    ----------
    client : MongoClient
        Active Mongo client instance.
    db_name : Optional[str]
        Database name override. Defaults to env `MONGODB_DB` or `emissions`.
    collection_name : Optional[str]
        Collection name override. Defaults to env `MONGODB_COLLECTION`
        or `emission_records`.
    """
    resolved_db = _resolve_config(db_name, "MONGODB_DB", DEFAULT_DB_NAME)
    resolved_collection = _resolve_config(
        collection_name,
        "MONGODB_COLLECTION",
        DEFAULT_COLLECTION_NAME,
    )
    return client[resolved_db][resolved_collection]


def save_emission_record(
    record: EmissionRecord,
    uri: Optional[str] = None,
    db_name: Optional[str] = None,
    collection_name: Optional[str] = None,
) -> str:
    """
    Persist an `EmissionRecord` document in MongoDB and return the inserted ID.

    Parameters
    ----------
    record : EmissionRecord
        Record to persist.
    uri : Optional[str]
        Mongo connection string. Defaults to env `MONGODB_URI`.
    db_name : Optional[str]
        Database target. Defaults to env `MONGODB_DB`.
    collection_name : Optional[str]
        Collection target. Defaults to env `MONGODB_COLLECTION`.
    """
    with mongo_client(uri) as client:
        collection = get_emission_collection(client, db_name, collection_name)
        payload = record.model_dump()
        insert_result = collection.insert_one(payload)
        return str(insert_result.inserted_id)

