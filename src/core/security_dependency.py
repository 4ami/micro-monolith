
from pydantic import ValidationError
from passlib.context import CryptContext
from uuid import UUID
from typing import Optional
from .app_settings import APP_SETTINGS
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from src.core.exceptions import UnAuthorizedException


class SecurityDependency:
    """
    Core security utility for password hashing and JWT lifecycle management.
    """

    crypt_context:CryptContext

    def __init__(self, context:CryptContext = CryptContext(schemes=["argon2"], deprecated="auto")):
        self.crypt_context = context
    
    def _create_jwt(self, data:dict, expire_delta:timedelta) -> str:
        """
        Internal helper to sign and encode a dictionary into a JWT string.

        :param data: The payload dictionary to be encoded.
        :param expire_delta: The duration from 'now' until the token expires.
        :return: Encoded JWT string.
        """
        to_encode = data.copy()
        now = datetime.now(timezone.utc)
        to_encode.update({"iat": now, "exp": (now + expire_delta)})
        return jwt.encode(claims=to_encode, key=APP_SETTINGS.SECRET_KEY, algorithm=APP_SETTINGS.SIGNING_ALGORITHM)
    
    def sign_access_jwt(
            self,
            user_uuid:UUID, 
            session_uuid:UUID,
            expire_delta:Optional[timedelta] = timedelta(minutes=APP_SETTINGS.TOKEN_EXPIRY_MINUTES),
            **kwargs
        ) -> str:
        """
        Generates a short-lived access token for user authorization.

        :param user_uuid: The unique ID of the user (sub).
        :param session_id: The unique ID of the login session (sid).
        :param expire_delta: Optional custom expiry; defaults to APP_SETTINGS.TOKEN_EXPIRY_MINUTES.
        :return: Signed access JWT.
        """

        claims = {
            "sid": str(session_uuid),
            "sub": str(user_uuid),
            "type": "access"
        }

        claims.update({
            k:v 
            for k,v in kwargs.items()
            if k not in {"sid", "sub", "type"}
            and v is not None
        })

        return self._create_jwt(data=claims, expire_delta=expire_delta)
    
    def sign_refresh_jwt(self, session_uuid:UUID,user_uuid:UUID)-> str:
        """
        Generates a long-lived refresh token used to renew sessions.

        :param session_id: The unique ID of the login session (sid).
        :param user_id: The unique ID of the user (sub).
        :return: Signed refresh JWT.
        """

        exp_delta = timedelta(days=APP_SETTINGS.REFRESH_TOKEN_EXPIRY_DAYS)
        claims = {"sid": str(session_uuid), "sub": str(user_uuid), "type": "refresh"}
        return self._create_jwt(data=claims, expire_delta=exp_delta)
    
    def hash_password(self, password:str) -> str:
        """
        Hashes a plaintext password.

        :param password: The raw password string.
        :return: A secure hashed string for storage.
        """
        return self.crypt_context.hash(secret=password)
    
    def verify_password(self, plain:str, hashed:str) -> bool:
        """
        Verifies a plaintext password against a stored bcrypt hash.

        :param plain: The raw password to verify.
        :param hashed: The hash retrieved from the database.
        :return: Boolean indicating a match.
        """
        try:
            return self.crypt_context.verify(secret=plain, hash=hashed)
        except Exception as e:
            # TODO:
            # - Remove print and add proper logging.
            print("Exception occured during password verification.")
            print(f"Type: {e.__class__.__name__}")
            print(f"Message: {e}")
            return False
        
    def decode_access_jwt(self, token:str) -> dict:
        """
        Decodes a JWT and validates its signature, expiration, and type.

        :param token: The encoded JWT string.
        :return: Validated token claims dict.
        :raises UnAuthorizedException: If token is invalid or not an 'access' token.
        """
        try:
            claims = jwt.decode(
                token=token, 
                key=APP_SETTINGS.SECRET_KEY, 
                algorithms=APP_SETTINGS.SIGNING_ALGORITHM
            )

            if claims.get("type") != "access":
                raise UnAuthorizedException()
            
            return claims
        except (JWTError, ValidationError) as e:
            raise UnAuthorizedException()
        
    def decode_refresh_jwt(self, token:str) -> dict:
        """
        Decodes a JWT and validates its signature, expiration, and type.

        :param token: The encoded JWT string.
        :return: Validated token claims dict.
        :raises UnAuthorizedException: If token is invalid or not an 'refresh' token.
        """
        try:
            claims = jwt.decode(token=token, key=APP_SETTINGS.SECRET_KEY, algorithms=APP_SETTINGS.SIGNING_ALGORITHM)
            if claims.get("type", None) != "refresh":
                raise UnAuthorizedException()
            return claims
        except (JWTError, ValidationError) as e:
            raise UnAuthorizedException()
        