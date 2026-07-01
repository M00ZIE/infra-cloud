from unittest.mock import MagicMock, patch
from src.services.blob_service import upload_blob


@patch("src.services.blob_service.BlobServiceClient")
def test_upload_blob_json(mock_blob):
    mock_blob.from_connection_string.return_value.get_container_client.return_value.get_blob_client.return_value.url = \
        "https://test.blob.core.windows.net/container/file.json"

    result = upload_blob(content='{"nome": "teste"}', filename="file.json")

    assert result["filename"] == "file.json"
    assert result["content_type"] == "application/json"
    assert result["size_bytes"] > 0


@patch("src.services.blob_service.BlobServiceClient")
def test_upload_blob_sem_filename(mock_blob):
    mock_blob.from_connection_string.return_value.get_container_client.return_value.get_blob_client.return_value.url = \
        "https://test.blob.core.windows.net/container/auto.json"

    result = upload_blob(content="dados")

    assert result["filename"].endswith(".json")


@patch("src.services.blob_service.BlobServiceClient")
def test_upload_blob_bytes(mock_blob):
    mock_blob.from_connection_string.return_value.get_container_client.return_value.get_blob_client.return_value.url = \
        "https://test.blob.core.windows.net/container/bin.dat"

    result = upload_blob(content=b"\x00\x01\x02", filename="bin.dat", content_type="application/octet-stream")

    assert result["filename"] == "bin.dat"
    assert result["size_bytes"] == 3
