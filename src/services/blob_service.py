import logging
import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional

from azure.storage.blob import (
    BlobServiceClient,
    BlobSasPermissions,
    generate_blob_sas,
    ContentSettings,
)

from ..shared.config import (
    STORAGE_CONNECTION_STRING,
    BLOB_CONTAINER_NAME,
    STORAGE_ACCOUNT_NAME,
)

logger = logging.getLogger(__name__)


def _get_blob_client():
    return BlobServiceClient.from_connection_string(STORAGE_CONNECTION_STRING)


def upload_blob(
    content: str | bytes,
    filename: Optional[str] = None,
    content_type: str = "application/json",
    container_name: str = BLOB_CONTAINER_NAME,
) -> dict:
    if not filename:
        ext = ".json" if content_type == "application/json" else ".txt"
        filename = f"{uuid.uuid4().hex}{ext}"

    blob_service = _get_blob_client()
    container_client = blob_service.get_container_client(container_name)

    if not container_client.exists():
        container_client.create_container()

    blob_client = container_client.get_blob_client(filename)

    if isinstance(content, str):
        content = content.encode("utf-8")

    blob_client.upload_blob(
        content,
        overwrite=True,
        content_settings=ContentSettings(content_type=content_type),
    )

    url = blob_client.url
    logger.info(f"Blob uploaded: {filename}")

    return {
        "filename": filename,
        "url": url,
        "container": container_name,
        "size_bytes": len(content),
        "content_type": content_type,
    }


def generate_sas_url(
    filename: str,
    expiry_hours: int = 1,
    container_name: str = BLOB_CONTAINER_NAME,
) -> str:
    sas_token = generate_blob_sas(
        account_name=STORAGE_ACCOUNT_NAME,
        container_name=container_name,
        blob_name=filename,
        account_key=None,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.now(timezone.utc) + timedelta(hours=expiry_hours),
    )

    blob_service = _get_blob_client()
    blob_client = blob_service.get_blob_client(container_name, filename)
    return f"{blob_client.url}?{sas_token}"
