"""HTTP requests shared by all the modules that call the Shinkansen API"""

from __future__ import annotations
import os
import requests
from .common import SHINKANSEN_API_V1_BASE_URL, ShinkansenException

DEFAULT_TIMEOUT_SECONDS = 60


class MessageHttpResponseError:
    """An error in the sync response to a message with:

    - error_code: The error code
    - error_message: Human-readable error message
    - transaction_id: The ID of the transaction with the error (optional)
    """

    def __init__(
        self, error_code: str, error_message: str, transaction_id: str = None
    ) -> None:
        self.error_code = error_code
        self.error_message = error_message
        self.transaction_id = transaction_id

    def __str__(self) -> str:
        return f"{self.error_code} ({self.error_message})"

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.error_code}, {self.error_message})"

    @classmethod
    def list_from_http_response(
        cls, response: requests.Response
    ) -> list[MessageHttpResponseError]:
        """Return the errors in a HTTP response, or an empty list if it isn't JSON"""
        try:
            errors = response.json()["errors"]
        except requests.exceptions.JSONDecodeError:
            return []
        return [
            cls(e["error_code"], e["error_message"], e.get("transaction_id"))
            for e in errors
        ]


class ApiError(ShinkansenException):
    """The Shinkansen API answered a query with an error:

    - http_status_code: The HTTP code of the response
    - raw_body: The body of the response, which explains the error
    """

    def __init__(self, http_status_code: int, raw_body: str) -> None:
        super().__init__(f"{http_status_code} ({raw_body})")
        self.http_status_code = http_status_code
        self.raw_body = raw_body


def _api_key_or_default(api_key: str = None) -> str:
    api_key = api_key or os.environ.get("SHINKANSEN_API_KEY")
    if not api_key:
        raise ShinkansenException(
            "No api_key argument and SHINKANSEN_API_KEY not found in env"
        )
    return api_key


def get_json(
    path: str,
    params: dict = None,
    api_key: str = None,
    base_url: str = None,
    session: requests.Session = None,
    timeout: float = None,
):
    """Queries the Shinkansen API. Raises ApiError unless it answers with a 200"""
    http = session if session is not None else requests
    response = http.get(
        url=f"{base_url or SHINKANSEN_API_V1_BASE_URL}{path}",
        params=params,
        headers={"Shinkansen-Api-Key": _api_key_or_default(api_key)},
        timeout=timeout or DEFAULT_TIMEOUT_SECONDS,
        allow_redirects=False,
    )
    if response.status_code != 200:
        raise ApiError(response.status_code, response.text)
    return response.json()


def post_message(
    path: str,
    body: str,
    signature: str,
    api_key: str = None,
    base_url: str = None,
    session: requests.Session = None,
    timeout: float = None,
) -> requests.Response:
    """Posts a signed message to the Shinkansen API.

    Redirects are not followed, since they would forward the API key and the
    message to another URL.
    """
    http = session if session is not None else requests
    return http.post(
        url=f"{base_url or SHINKANSEN_API_V1_BASE_URL}{path}",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Shinkansen-Api-Key": _api_key_or_default(api_key),
            "Shinkansen-JWS-Signature": signature,
        },
        timeout=timeout or DEFAULT_TIMEOUT_SECONDS,
        allow_redirects=False,
    )
