import logging
import json
import azure.functions as func

from src.services.blob_service import upload_blob
from src.services.cosmos_service import create_document, query_documents, list_documents
from src.shared.error_handler import error_response

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="upload", methods=["POST"])
def upload_file(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("upload_file triggered")

    try:
        body = req.get_body().decode("utf-8")
    except Exception as e:
        return error_response(400, f"Erro ao ler body: {str(e)}")

    if not body:
        return error_response(400, "Body vazio")

    content_type = req.headers.get("Content-Type", "application/json")
    filename = req.headers.get("X-Filename") or None

    try:
        result = upload_blob(content=body, filename=filename, content_type=content_type)
        return func.HttpResponse(
            json.dumps({"mensagem": "Arquivo salvo", "blob": result}, ensure_ascii=False),
            status_code=201,
            mimetype="application/json",
        )
    except Exception as e:
        logging.exception("Erro upload blob")
        return error_response(500, f"Erro ao salvar blob: {str(e)}")


@app.route(route="documents", methods=["POST"])
def save_document(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("save_document triggered")

    try:
        body = req.get_json()
    except ValueError:
        return error_response(400, "Body deve ser JSON valido")

    if not body:
        return error_response(400, "Body vazio")

    category = body.pop("category", "default")
    doc_id = body.pop("id", None)

    try:
        created = create_document(data=body, category=category, doc_id=doc_id)
        return func.HttpResponse(
            json.dumps({"mensagem": "Documento criado", "documento": created}, ensure_ascii=False, default=str),
            status_code=201,
            mimetype="application/json",
        )
    except Exception as e:
        logging.exception("Erro criar documento")
        return error_response(500, f"Erro ao criar documento: {str(e)}")


@app.route(route="documents/filter", methods=["GET"])
def filter_documents(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("filter_documents triggered")

    category = req.params.get("category")
    field = req.params.get("field")
    value = req.params.get("value")

    if not any([category, field]):
        return error_response(400, "Use ?category=xxx ou ?field=nome&value=xxx")

    conditions = []
    parameters = []

    if category:
        conditions.append("c.category = @category")
        parameters.append({"name": "@category", "value": category})

    if field and value:
        conditions.append(f"c.data.{field} = @value")
        parameters.append({"name": "@value", "value": value})
    elif field and not value:
        conditions.append(f"IS_DEFINED(c.data.{field})")

    where_clause = " AND ".join(conditions)
    query = f"SELECT * FROM c WHERE {where_clause}"

    try:
        results = query_documents(query=query, parameters=parameters)
        return func.HttpResponse(
            json.dumps({"quantidade": len(results), "resultados": results}, ensure_ascii=False, default=str),
            mimetype="application/json",
        )
    except Exception as e:
        logging.exception("Erro consulta Cosmos")
        return error_response(500, f"Erro na consulta: {str(e)}")


@app.route(route="documents", methods=["GET"])
def list_documents_handler(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("list_documents triggered")

    try:
        page = int(req.params.get("page", 1))
        page_size = int(req.params.get("size", 20))
    except ValueError:
        return error_response(400, "page e size devem ser numeros")

    if page < 1:
        page = 1
    if page_size < 1 or page_size > 100:
        page_size = 20

    try:
        result = list_documents(page=page, page_size=page_size)
        return func.HttpResponse(
            json.dumps(result, ensure_ascii=False, default=str),
            mimetype="application/json",
        )
    except Exception as e:
        logging.exception("Erro listar documentos")
        return error_response(500, f"Erro ao listar: {str(e)}")
