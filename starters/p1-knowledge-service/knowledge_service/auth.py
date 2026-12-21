"""Small server-side bearer directory for the starter; replace with verified OIDC at L2."""
import hmac
import json
import os

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field


class Principal(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True, strict=True)
    subject: str = Field(min_length=1)
    role: str = Field(pattern=r'^[a-z_]{1,32}$')


def token_directory(tokens: dict | None = None) -> dict[str, Principal]:
    values = tokens if tokens is not None else json.loads(os.environ.get('P1_AUTH_TOKENS', '{}'))
    if not isinstance(values, dict) or any(not isinstance(key, str) or not key for key in values):
        raise ValueError('P1_AUTH_TOKENS must map nonempty bearer tokens to principals')
    return {key: Principal.model_validate(value) for key, value in values.items()}


def authenticate(directory: dict[str, Principal], credentials) -> Principal:
    if credentials is not None:
        for token, principal in directory.items():
            if hmac.compare_digest(token.encode(), credentials.credentials.encode()):
                return principal
    raise HTTPException(401, 'A configured bearer token is required', headers={'WWW-Authenticate': 'Bearer'})
