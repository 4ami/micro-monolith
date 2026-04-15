from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from datetime import datetime, timezone
from pydantic import ValidationError
from fastapi import status
from ..localization import Localization
from .custom_exceptions import RateLimitException
from slowapi.errors import RateLimitExceeded

def http_exceptions_handler(req: Request, exc:HTTPException):
    error = {
        "status_code": exc.status_code,
        "message": Localization(accept_language=req.headers.get('accept-language')).t(exc.detail),
        "message_key": exc.detail,
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=error,
        headers=exc.headers,
    )

def rate_limit_exception_handler(req:Request, exc:RateLimitException):
    error = {
        "status_code": exc.status_code,
        "message": Localization(
            accept_language=req.headers.get('accept-language')
        ).t(exc.detail).format(inject_here = getattr(exc, "lockout_time_minutes", "")),
        "message_key": exc.detail,
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=error,
        headers=exc.headers,
    )

def limit_exceed_exception_handler(req:Request, exc:RateLimitExceeded):
    error = {
        "status_code": exc.status_code,
        "message": Localization(
            accept_language=req.headers.get('accept-language')
        ).t("RATE_LIMIT_ERROR"),
        "message_key": "RATE_LIMIT_ERROR",
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=error,
        headers=exc.headers,
    )

def validation_exception_handler(req:Request, exc:ValidationError):
    error = {
        "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
        "message": Localization(accept_language=req.headers.get('accept-language')).t('UNPROCESSABLE_ENTITY'),
        "message_key": "UNPROCESSABLE_ENTITY",
        "errors": exc.errors(),
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error
    )

def value_error_exception_handler(req:Request, exc:RequestValidationError):
    errors_list = exc.errors()
    if errors_list:
        raw_msg = errors_list[0].get("msg", "UNPROCESSABLE_ENTITY")
        clean_key = raw_msg.replace("Value error, ", "")
        
        field_name = errors_list[0].get("loc")[-1]
    else:
        clean_key = "UNPROCESSABLE_ENTITY"
        field_name = "unknown"
    error = {
        "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
        "message": Localization(accept_language=req.headers.get('accept-language')).t(clean_key),
        "message_key": clean_key,
        "field_name": field_name,
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error
    )

def universal_exception_handler(req:Request, exc:Exception):
    error = {
        "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "message": Localization(accept_language=req.headers.get('accept-language')).t('INTERNAL_SERVER_ERROR'),
        "message_key": "INTERNAL_SERVER_ERROR",
        "error_type": exc.__class__.__name__,
        "timestamp": datetime.now(tz=timezone.utc).isoformat()
    }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error
    )