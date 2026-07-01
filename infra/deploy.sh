#!/bin/bash
# ---------------------------------------------------------------------------
# deploy.sh — Deploy completo via Azure CLI (alternativa ao Bicep)
#
# Uso:
#   chmod +x deploy.sh
#   ./deploy.sh [sufixo] [localizacao]
#
# Exemplo:
#   ./deploy.sh meuapp brazilsouth
# ---------------------------------------------------------------------------

set -e

SUFFIX="${1:-app}"
LOCATION="${2:-brazilsouth}"
APP_NAME="serverless-${SUFFIX}"
RG_NAME="rg-${APP_NAME}"
STORAGE_NAME="st$(echo ${APP_NAME} | tr -d '-')"
FUNC_NAME="func-${APP_NAME}"
COSMOS_NAME="cosmos-$(echo ${APP_NAME} | tr -d '-')"
APPI_NAME="appi-${APP_NAME}"
LAW_NAME="law-${APP_NAME}"

echo "============================================"
echo " Deploy Azure Serverless App"
echo " App:     ${APP_NAME}"
echo " Regiao:  ${LOCATION}"
echo "============================================"

# 1. Resource Group
echo "[1/7] Criando Resource Group..."
az group create --name "${RG_NAME}" --location "${LOCATION}" --output none

# 2. Storage Account
echo "[2/7] Criando Storage Account..."
az storage account create \
  --name "${STORAGE_NAME}" \
  --resource-group "${RG_NAME}" \
  --location "${LOCATION}" \
  --sku Standard_LRS \
  --kind StorageV2 \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false \
  --output none

STORAGE_CS=$(az storage account show-connection-string \
  --name "${STORAGE_NAME}" \
  --resource-group "${RG_NAME}" \
  --query connectionString -o tsv)

az storage container create \
  --name "uploads" \
  --connection-string "${STORAGE_CS}" \
  --output none

# 3. Cosmos DB (Serverless)
echo "[3/7] Criando Cosmos DB (NoSQL, serverless)..."
az cosmosdb create \
  --name "${COSMOS_NAME}" \
  --resource-group "${RG_NAME}" \
  --locations regionName="${LOCATION}" \
  --default-consistency-level Session \
  --capabilities EnableServerless \
  --kind GlobalDocumentDB \
  --output none

az cosmosdb sql database create \
  --account-name "${COSMOS_NAME}" \
  --resource-group "${RG_NAME}" \
  --name "appdb" \
  --output none

az cosmosdb sql container create \
  --account-name "${COSMOS_NAME}" \
  --resource-group "${RG_NAME}" \
  --database-name "appdb" \
  --name "documents" \
  --partition-key-path "/category" \
  --output none

COSMOS_ENDPOINT=$(az cosmosdb show \
  --name "${COSMOS_NAME}" \
  --resource-group "${RG_NAME}" \
  --query documentEndpoint -o tsv)

COSMOS_KEY=$(az cosmosdb keys list \
  --name "${COSMOS_NAME}" \
  --resource-group "${RG_NAME}" \
  --query primaryMasterKey -o tsv)

# 4. Log Analytics
echo "[4/7] Criando Log Analytics..."
az monitor log-analytics workspace create \
  --resource-group "${RG_NAME}" \
  --workspace-name "${LAW_NAME}" \
  --location "${LOCATION}" \
  --output none

# 5. Application Insights
echo "[5/7] Criando Application Insights..."
az monitor app-insights component create \
  --app "${APPI_NAME}" \
  --resource-group "${RG_NAME}" \
  --location "${LOCATION}" \
  --kind web \
  --application-type web \
  --workspace "${LAW_NAME}" \
  --output none

APPI_KEY=$(az monitor app-insights component show \
  --app "${APPI_NAME}" \
  --resource-group "${RG_NAME}" \
  --query instrumentationKey -o tsv)

# 6. Function App (Consumption)
echo "[6/7] Criando Function App..."
az functionapp create \
  --name "${FUNC_NAME}" \
  --resource-group "${RG_NAME}" \
  --storage-account "${STORAGE_NAME}" \
  --consumption-plan-location "${LOCATION}" \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --output none

# 7. Configurar App Settings
echo "[7/7] Configurando App Settings..."
az functionapp config appsettings set \
  --name "${FUNC_NAME}" \
  --resource-group "${RG_NAME}" \
  --settings \
    "STORAGE_CONNECTION_STRING=${STORAGE_CS}" \
    "STORAGE_ACCOUNT_NAME=${STORAGE_NAME}" \
    "BLOB_CONTAINER_NAME=uploads" \
    "COSMOS_ENDPOINT=${COSMOS_ENDPOINT}" \
    "COSMOS_KEY=${COSMOS_KEY}" \
    "COSMOS_DATABASE_NAME=appdb" \
    "COSMOS_CONTAINER_NAME=documents" \
    "APPINSIGHTS_INSTRUMENTATIONKEY=${APPI_KEY}" \
  --output none

echo ""
echo "============================================"
echo " Deploy concluido!"
echo " Function App: https://${FUNC_NAME}.azurewebsites.net"
echo "============================================"
echo ""
echo " Endpoints:"
echo "   POST /api/upload"
echo "   POST /api/documents"
echo "   GET  /api/documents"
echo "   GET  /api/documents/filter"
echo ""
echo " Para publicar o codigo:"
echo "   cd azure-serverless-app"
echo "   func azure functionapp publish ${FUNC_NAME}"
