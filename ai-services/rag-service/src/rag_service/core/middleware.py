import logging
import re
import time
from rag_service.core.exceptions import internal_server_error_handler

from uuid import uuid4

from fastapi import Request

logger = logging.getLogger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"
REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._:-]{1,128}")


async def request_id_middleware(request: Request, call_next):
    incoming_request_id = request.headers.get(REQUEST_ID_HEADER)

    if incoming_request_id and REQUEST_ID_PATTERN.fullmatch(
        incoming_request_id
    ):
        request_id = incoming_request_id
    else:
        request_id = str(uuid4())

    request.state.request_id = request_id

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.info(
            "Request completed | request_id=%s | method=%s | path=%s "
            "| status_code=%s | duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )

        response.headers[REQUEST_ID_HEADER] = request_id

        return response

    except Exception as exc:
        response = internal_server_error_handler(request, exc)

        response.headers[REQUEST_ID_HEADER] = request_id

        return response
