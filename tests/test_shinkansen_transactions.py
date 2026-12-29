import pytest
from unittest.mock import Mock
from shinkansen.common import ShinkansenException
from shinkansen.responses import PayoutResponse
from shinkansen.transactions import ApiError, TransactionQueries

TRANSACTIONS_URL = "https://api.shinkansen.finance/v1/transactions"
API_KEY_HEADER = {"Shinkansen-Api-Key": "apikey123"}


@pytest.fixture
def queries():
    return TransactionQueries("apikey123")


def test_status(requests_mock, queries):
    requests_mock.get(
        f"{TRANSACTIONS_URL}/5e5a7344/status",
        request_headers=API_KEY_HEADER,
        json={"shinkansen_transaction_status": "pending"},
    )
    assert queries.status("5e5a7344") == "pending"


def test_status_by_transaction_id(requests_mock, queries):
    requests_mock.get(
        f"{TRANSACTIONS_URL}/1545e0f0/status_by_id",
        request_headers=API_KEY_HEADER,
        json={"shinkansen_transaction_status": "ok"},
    )
    assert queries.status_by_transaction_id("1545e0f0") == "ok"


def test_response(requests_mock, queries):
    requests_mock.get(
        f"{TRANSACTIONS_URL}/5e5a7344/response",
        request_headers=API_KEY_HEADER,
        json={
            "transaction_type": "payout",
            "transaction_id": "1545e0f0",
            "shinkansen_transaction_id": "5e5a7344",
            "shinkansen_transaction_status": "error",
            "shinkansen_transaction_message": "error",
            "response_id": "aa9ba434",
            "response_status": "error_creditor_account_not_found",
            "response_message": "Account not found",
            "settlement_date": None,
        },
    )
    response = queries.response("5e5a7344")
    assert isinstance(response, PayoutResponse)
    assert response.response_status == "error_creditor_account_not_found"


def test_list_sends_the_filters(requests_mock, queries):
    transactions = [{"shinkansen_transaction_status": "pending", "transaction": {}}]
    requests_mock.get(TRANSACTIONS_URL, json=transactions)
    assert queries.list(shinkansen_transaction_status="pending", limit=10) == (
        transactions
    )
    assert requests_mock.last_request.qs == {
        "transaction_type": ["payout"],
        "shinkansen_transaction_status": ["pending"],
        "limit": ["10"],
    }


@pytest.mark.parametrize(
    "status_code, body", [(403, "Invalid API Key"), (404, "Transaction not found")]
)
def test_query_error(requests_mock, queries, status_code, body):
    requests_mock.get(
        f"{TRANSACTIONS_URL}/5e5a7344/status", status_code=status_code, text=body
    )
    with pytest.raises(ApiError) as error:
        queries.status("5e5a7344")
    assert error.value.http_status_code == status_code
    assert error.value.raw_body == body


def test_query_without_api_key(monkeypatch):
    monkeypatch.delenv("SHINKANSEN_API_KEY", raising=False)
    with pytest.raises(ShinkansenException, match="No api_key"):
        TransactionQueries().status("5e5a7344")


def test_query_with_custom_connection():
    session = Mock()
    session.get.return_value.status_code = 200
    session.get.return_value.json.return_value = {"shinkansen_transaction_status": "ok"}
    queries = TransactionQueries(
        "apikey123", "https://dev.shinkansen.finance/v1", session, timeout=5
    )
    assert queries.status("../5e5a7344") == "ok"
    session.get.assert_called_once_with(
        url="https://dev.shinkansen.finance/v1/transactions/..%2F5e5a7344/status",
        params=None,
        headers=API_KEY_HEADER,
        timeout=5,
        allow_redirects=False,
    )
