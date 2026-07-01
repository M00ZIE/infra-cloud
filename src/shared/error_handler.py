import json
import azure.functions as func


def error_response(status_code: int, message: str) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps({"erro": message, "status": status_code}, ensure_ascii=False),
        status_code=status_code,
        mimetype="application/json",
    )


def ok_response(data, status_code: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(data, ensure_ascii=False, default=str),
        status_code=status_code,
        mimetype="application/json",
    )
