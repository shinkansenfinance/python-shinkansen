from __future__ import annotations
import requests
from urllib.parse import quote
from .responses import Response
from .transport import ApiError, get_json


def _path_segment(value: str) -> str:
    return quote(value, safe="")


class TransactionQueries:
    """Queries about the transactions already sent to Shinkansen.

    All the methods raise ApiError if the API answers with an error, such as a
    404 when the transaction doesn't exist, and
    requests.exceptions.RequestException if there is no answer.
    """

    def __init__(
        self,
        api_key: str = None,
        base_url: str = None,
        session: requests.Session = None,
        timeout: float = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.session = session
        self.timeout = timeout

    def status(self, shinkansen_transaction_id: str) -> str:
        """Returns the status of a transaction: "ok", "error" or "pending" """
        return self._status(
            f"/transactions/{_path_segment(shinkansen_transaction_id)}/status"
        )

    def status_by_transaction_id(self, transaction_id: str) -> str:
        """Same as status(), but using the ID you set on the transaction"""
        return self._status(
            f"/transactions/{_path_segment(transaction_id)}/status_by_id"
        )

    def response(self, shinkansen_transaction_id: str) -> Response:
        """Returns the response of a transaction that is no longer pending"""
        return Response.from_json_dict(
            self._get(
                f"/transactions/{_path_segment(shinkansen_transaction_id)}/response"
            )
        )

    def list(self, transaction_type: str = "payout", **filters) -> list[dict]:
        """Returns the transactions that match the filters, as sent by the API.

        The filters are the query parameters of the API, such as after_datetime,
        shinkansen_transaction_status or limit.
        """
        return self._get(
            "/transactions", {"transaction_type": transaction_type, **filters}
        )

    def _status(self, path: str) -> str:
        return self._get(path)["shinkansen_transaction_status"]

    def _get(self, path: str, params: dict = None):
        return get_json(
            path, params, self.api_key, self.base_url, self.session, self.timeout
        )
