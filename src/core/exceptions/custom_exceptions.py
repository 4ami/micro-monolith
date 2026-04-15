from fastapi.exceptions import HTTPException
from fastapi import status
from ..app_settings import APP_SETTINGS

class NotFoundException(HTTPException):
    def __init__(self, detail:str = "RESOURCE_NOT_FOUND"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class ConflictException(HTTPException):
    def __init__(self, detail:str = "RESOURCE_CONFLICT"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)

class BadRequestException(HTTPException):
    def __init__(self, detail:str = "BAD_REQUEST"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class ForbiddenException(HTTPException):
    def __init__(self, detail:str = "FORBBIDEN"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)

class UnAuthorizedException(HTTPException):
    def __init__(self, detail:str = "UNAUTHORIZED"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authentication": "Bearer"})

class RateLimitException(HTTPException):
    lockout_time_minutes:int
    def __init__(self, detail:str = "RATE_LIMIT_ERROR", lockout_time_minutes:int = APP_SETTINGS.RATE_LIMIT_LOCKOUT_MINUTES):
        self.lockout_time_minutes = lockout_time_minutes
        super().__init__(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=detail, headers={"Retry-After": str(lockout_time_minutes * 60)})
