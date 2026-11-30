import logging
import re
import uuid

from flask import Flask, g, has_request_context, jsonify, render_template, request
from werkzeug.exceptions import HTTPException, InternalServerError

REQUEST_ID_HEADER = "X-Request-ID"

# Aceita o ID enviado pelo cliente apenas se for "seguro": evita header/log injection.
_VALID_CLIENT_ID = re.compile(r"^[A-Za-z0-9._-]{1,128}$")

LOG_FORMAT = "%(asctime)s %(levelname)s [request_id=%(request_id)s] %(name)s: %(message)s"


def get_request_id() -> str:
    """Request ID da requisicao atual ("-" fora de uma requisicao)."""
    if has_request_context():
        return getattr(g, "request_id", "-")
    return "-"


def _resolve_request_id() -> str:
    client_id = request.headers.get(REQUEST_ID_HEADER, "").strip()
    if client_id and _VALID_CLIENT_ID.match(client_id):
        return client_id
    return str(uuid.uuid4())


class RequestIdLogFilter(logging.Filter):
    """Acrescenta o request_id a todo registro de log."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_request_id()
        return True


def _configure_logging(app: Flask) -> None:
    logger = app.logger
    if any(isinstance(f, RequestIdLogFilter) for f in logger.filters):
        return
    # Filtro no logger: todo registro ganha request_id antes de chegar a qualquer handler.
    logger.addFilter(RequestIdLogFilter())
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.propagate = False


def _is_api_request() -> bool:
    return request.path == "/api" or request.path.startswith("/api/")


def _error_response(error: HTTPException):
    request_id = get_request_id()
    if _is_api_request():
        body = {
            "error": error.name,
            "message": error.description,
            "status": error.code,
            "request_id": request_id,
        }
        return jsonify(body), error.code
    return (
        render_template("error.html", error=error, request_id=request_id),
        error.code,
    )


def init_request_id(app: Flask) -> None:
    _configure_logging(app)

    @app.before_request
    def assign_request_id():
        g.request_id = _resolve_request_id()

    @app.after_request
    def add_request_id_header(response):
        response.headers[REQUEST_ID_HEADER] = get_request_id()
        app.logger.info("%s %s -> %s", request.method, request.path, response.status_code)
        return response

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        app.logger.warning("Erro %s em %s: %s", error.code, request.path, error.description)
        return _error_response(error)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Erro inesperado em %s", request.path)
        return _error_response(InternalServerError())
