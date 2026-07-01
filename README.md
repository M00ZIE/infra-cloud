# azure-serverless-app

Sistema cloud serverless com Azure Functions + Blob Storage + Cosmos DB.

## Arquitetura

```
┌──────────┐     ┌─────────────────────────────────┐
│  Client  │────▶│  Azure Functions (Consumption)   │
└──────────┘     │                                  │
                 │  POST /api/upload    → Blob      │
                 │  POST /api/documents → Cosmos DB │
                 │  GET  /api/documents → Cosmos DB │
                 │  GET  /api/documents/filter       │
                 └──────────┬──────────────────────┘
                            │
              ┌─────────────┴──────────────┐
              │                            │
    ┌─────────┴────────┐    ┌──────────────┴─────────┐
    │  Blob Storage    │    │  Cosmos DB (NoSQL)     │
    │  container:      │    │  db: appdb             │
    │  uploads         │    │  container: documents   │
    └──────────────────┘    └────────────────────────┘
              │                            │
              └─────────────┬──────────────┘
                            │
                   ┌────────┴────────┐
                   │ App Insights    │
                   │ + Log Analytics │
                   └─────────────────┘
```

## Estrutura

```
azure-serverless-app/
├── function_app.py              # Azure Functions v2 (entry point)
├── src/
│   ├── shared/
│   │   ├── config.py            # Configuracoes (env vars)
│   │   ├── error_handler.py     # Respostas padronizadas
│   │   └── models.py            # Schemas
│   └── services/
│       ├── blob_service.py      # Azure Blob Storage SDK
│       └── cosmos_service.py    # Azure Cosmos DB SDK
├── tests/
│   ├── conftest.py
│   ├── test_blob_service.py
│   └── test_cosmos_service.py
├── infra/
│   ├── main.bicep               # IaC (Bicep)
│   └── deploy.sh                # IaC (Azure CLI)
├── .github/workflows/
│   └── deploy.yml               # CI/CD
├── requirements.txt
├── host.json
└── README.md
```

## Camadas

| Camada | Responsabilidade |
|---|---|
| **Functions** (`function_app.py`) | Controller — recebe HTTP, valida, orquestra |
| **Services** (`src/services/`) | Lógica de negócio — SDK do Azure |
| **Shared** (`src/shared/`) | Config, modelos, tratamento de erros |

## API

### 1. Upload de arquivo → Blob Storage

```bash
curl -X POST "https://<host>/api/upload" \
  -H "Content-Type: application/json" \
  -H "X-Filename: dados.json" \
  -d '{"nome": "teste", "valor": 100}'
```

```json
{
  "mensagem": "Arquivo salvo com sucesso",
  "blob": {
    "filename": "dados.json",
    "url": "https://<storage>.blob.core.windows.net/uploads/dados.json",
    "container": "uploads",
    "size_bytes": 28,
    "content_type": "application/json"
  }
}
```

### 2. Criar documento → Cosmos DB

```bash
curl -X POST "https://<host>/api/documents" \
  -H "Content-Type: application/json" \
  -d '{"nome": "Produto A", "preco": 29.90, "category": "produtos"}'
```

```json
{
  "mensagem": "Documento criado com sucesso",
  "documento": {
    "id": "a1b2c3d4...",
    "category": "produtos",
    "data": {"nome": "Produto A", "preco": 29.90},
    "createdAt": "2026-07-01T12:00:00Z",
    "updatedAt": "2026-07-01T12:00:00Z"
  }
}
```

### 3. Filtrar documentos no Cosmos DB

```bash
# Por categoria
curl "https://<host>/api/documents/filter?category=produtos"

# Por campo específico
curl "https://<host>/api/documents/filter?field=preco&value=29.90"
```

```json
{
  "quantidade": 3,
  "filtros": {"category": "produtos", "field": null, "value": null},
  "resultados": [...]
}
```

### 4. Listar documentos (paginado)

```bash
curl "https://<host>/api/documents?page=1&size=20"
```

```json
{
  "items": [...],
  "page": 1,
  "page_size": 20,
  "total": 45,
  "total_pages": 3,
  "has_next": true
}
```

## Rodar local

```bash
pip install -r requirements-dev.txt
cp local.settings.json.example local.settings.json
# (edite local.settings.json com suas credenciais ou use Azurite + emulador Cosmos)
func start
```

## Testes

```bash
python -m pytest tests/ -v
```

## Deploy

### Via Bicep

```bash
az group create --name rg-serverless-app --location brazilsouth
az deployment group create \
  --resource-group rg-serverless-app \
  --template-file infra/main.bicep \
  --parameters appName=serverless-app
func azure functionapp publish func-serverless-app
```

### Via CLI (deploy.sh)

```bash
chmod +x infra/deploy.sh
./infra/deploy.sh meuapp brazilsouth
func azure functionapp publish func-serverless-meuapp
```
