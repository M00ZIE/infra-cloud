import os
import sys

# Garante que o src está no path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Mock de environment pra testes
os.environ.setdefault("STORAGE_CONNECTION_STRING", "DefaultEndpointsProtocol=https;AccountName=test;AccountKey=dGVzdA==;EndpointSuffix=core.windows.net")
os.environ.setdefault("STORAGE_ACCOUNT_NAME", "testaccount")
os.environ.setdefault("BLOB_CONTAINER_NAME", "testcontainer")
os.environ.setdefault("COSMOS_ENDPOINT", "https://test-cosmos.documents.azure.com:443/")
os.environ.setdefault("COSMOS_KEY", "dGVzdEtleQ==")
os.environ.setdefault("COSMOS_DATABASE_NAME", "testdb")
os.environ.setdefault("COSMOS_CONTAINER_NAME", "testcontainer")
