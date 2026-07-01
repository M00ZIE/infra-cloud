from unittest.mock import MagicMock, patch
from src.services.cosmos_service import create_document, query_documents, list_documents


def _setup_cosmos_mock(mock_client_class):
    mock_container = MagicMock()
    mock_db = MagicMock()
    mock_db.get_container_client.return_value = mock_container
    mock_client = MagicMock()
    mock_client.get_database_client.return_value = mock_db
    mock_client_class.return_value = mock_client
    return mock_container


@patch("src.services.cosmos_service.CosmosClient")
def test_create_document(mock_cosmos):
    container = _setup_cosmos_mock(mock_cosmos)
    container.create_item.return_value = {"id": "abc", "category": "teste"}

    result = create_document(data={"nome": "teste"}, doc_id="abc")

    assert result["id"] == "abc"
    container.create_item.assert_called_once()


@patch("src.services.cosmos_service.CosmosClient")
def test_query_documents(mock_cosmos):
    container = _setup_cosmos_mock(mock_cosmos)
    container.query_items.return_value = [{"id": "1"}, {"id": "2"}]

    results = query_documents("SELECT * FROM c", [{"name": "@cat", "value": "vendas"}])

    assert len(results) == 2


@patch("src.services.cosmos_service.CosmosClient")
def test_list_documents(mock_cosmos):
    container = _setup_cosmos_mock(mock_cosmos)
    items = [{"id": str(i)} for i in range(5)]
    container.query_items.side_effect = [[5], items]

    result = list_documents(page=1, page_size=5)

    assert result["total"] == 5
    assert result["total_pages"] == 1
    assert result["has_next"] is False


@patch("src.services.cosmos_service.CosmosClient")
def test_list_documents_paginado(mock_cosmos):
    container = _setup_cosmos_mock(mock_cosmos)
    items = [{"id": str(i)} for i in range(10)]
    container.query_items.side_effect = [[25], items]

    result = list_documents(page=2, page_size=10)

    assert result["total"] == 25
    assert result["page"] == 2
    assert result["total_pages"] == 3
    assert result["has_next"] is True
