import os

# ---------------------------------------------------------------------------
# Blob Storage
# ---------------------------------------------------------------------------
STORAGE_CONNECTION_STRING = os.environ.get("STORAGE_CONNECTION_STRING", "")
STORAGE_ACCOUNT_NAME = os.environ.get("STORAGE_ACCOUNT_NAME", "")
BLOB_CONTAINER_NAME = os.environ.get("BLOB_CONTAINER_NAME", "uploads")

# ---------------------------------------------------------------------------
# Cosmos DB
# ---------------------------------------------------------------------------
COSMOS_ENDPOINT = os.environ.get("COSMOS_ENDPOINT", "")
COSMOS_KEY = os.environ.get("COSMOS_KEY", "")
COSMOS_DATABASE_NAME = os.environ.get("COSMOS_DATABASE_NAME", "appdb")
COSMOS_CONTAINER_NAME = os.environ.get("COSMOS_CONTAINER_NAME", "documents")

# ---------------------------------------------------------------------------
# Application Insights
# ---------------------------------------------------------------------------
APPINSIGHTS_CONNECTION_STRING = os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING", "")
