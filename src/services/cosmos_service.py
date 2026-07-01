import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from azure.cosmos import CosmosClient, exceptions

from ..shared.config import (
    COSMOS_ENDPOINT,
    COSMOS_KEY,
    COSMOS_DATABASE_NAME,
    COSMOS_CONTAINER_NAME,
)

logger = logging.getLogger(__name__)


def _get_container():
    client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)
    database = client.get_database_client(COSMOS_DATABASE_NAME)
    return database.get_container_client(COSMOS_CONTAINER_NAME)


def create_document(
    data: dict[str, Any],
    category: str = "default",
    doc_id: str = None,
) -> dict:
    container = _get_container()
    now = datetime.now(timezone.utc).isoformat()

    document = {
        "id": doc_id or str(uuid.uuid4()),
        "category": category,
        "data": data.get("data", data),
        "createdAt": now,
        "updatedAt": now,
    }

    created = container.create_item(body=document)
    logger.info(f"Document created: {created['id']}")

    return created


def query_documents(
    query: str,
    parameters: list[dict[str, Any]] = None,
    container_name: str = COSMOS_CONTAINER_NAME,
) -> list[dict]:
    container = _get_container()

    items = container.query_items(
        query=query,
        parameters=parameters or [],
        enable_cross_partition_query=True,
    )

    results = list(items)
    logger.info(f"Query returned {len(results)} docs")
    return results


def list_documents(
    page: int = 1,
    page_size: int = 20,
    container_name: str = COSMOS_CONTAINER_NAME,
) -> dict:
    container = _get_container()

    count_query = "SELECT VALUE COUNT(1) FROM c"
    total = list(container.query_items(
        query=count_query,
        enable_cross_partition_query=True,
    ))[0]

    offset = (page - 1) * page_size

    query = "SELECT * FROM c OFFSET @offset LIMIT @limit"
    items = list(container.query_items(
        query=query,
        parameters=[
            {"name": "@offset", "value": offset},
            {"name": "@limit", "value": page_size},
        ],
        enable_cross_partition_query=True,
    ))

    total_pages = max(1, (total + page_size - 1) // page_size) if total > 0 else 1

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
    }


def get_document(doc_id: str, partition_key: str = None) -> dict | None:
    container = _get_container()
    try:
        return container.read_item(item=doc_id, partition_key=partition_key or doc_id)
    except exceptions.CosmosResourceNotFoundError:
        return None
