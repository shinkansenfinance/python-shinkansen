import json
import pytest
from shinkansen import jws, notifications
from shinkansen.common import SHINKANSEN, FinancialInstitution
from tests.test_shinkansen_jws import new_certificate, new_rsa_key

RECEIVER = FinancialInstitution("TAMAGOTCHI")


def notification_json(**fields) -> str:
    return json.dumps(
        {
            "document": {
                "header": {
                    "message_id": "d562602e-2fec-4072-81a0-d84b6b0ea5d3",
                    "shinkansen_message_id": "0421c147-1d4a-484c-b855-9dcd8b9b67d9",
                    "creation_date": "2026-06-30T14:41:00Z",
                    "sender": {"fin_id_schema": "SHINKANSEN", "fin_id": "SHINKANSEN"},
                    "receiver": {"fin_id_schema": "SHINKANSEN", "fin_id": "TAMAGOTCHI"},
                },
                "notifications": [{"notification_id": "4e0309bd", **fields}],
            }
        }
    )


def load_notification(**fields) -> notifications.Notification:
    message = notifications.NotificationMessage.from_json(notification_json(**fields))
    return message.notifications[0]


def test_load_payout_reversal():
    notification = load_notification(
        notification_type="payout_reversal",
        shinkansen_notification_id="0421c147",
        notification_date="2026-06-30T14:41:00Z",
        referenced_shinkansen_transaction_id="6f11ea4d",
        referenced_transaction_id="6adf8e53",
        reversal_reason="error_creditor_account_closed",
        reversal_message="Account closed",
    )
    assert isinstance(notification, notifications.PayoutReversalNotification)
    assert notification.notification_id == "4e0309bd"
    assert notification.shinkansen_notification_id == "0421c147"
    assert notification.notification_date == "2026-06-30T14:41:00Z"
    assert notification.referenced_shinkansen_transaction_id == "6f11ea4d"
    assert notification.referenced_transaction_id == "6adf8e53"
    assert notification.reversal_reason == "error_creditor_account_closed"
    assert notification.reversal_message == "Account closed"


def test_load_payin():
    notification = load_notification(
        notification_type="payin",
        currency="CLP",
        amount="1000000.000000",
        debtor={"name": "Test Debtor"},
        creditor={"name": "Test Creditor"},
    )
    assert isinstance(notification, notifications.PayinNotification)
    assert notification.currency == "CLP"
    assert notification.amount == "1000000.000000"
    assert notification.debtor["name"] == "Test Debtor"
    assert notification.creditor["name"] == "Test Creditor"


def test_load_payout_metadata():
    notification = load_notification(
        notification_type="metadata",
        shinkansen_transaction_ids=["6f11ea4d"],
        payment_operator_metadata={"batch_payment_id": "74493480"},
        shinkansen_delivered_at="2025-08-19T19:12:53Z",
    )
    assert isinstance(notification, notifications.PayoutMetadataNotification)
    assert notification.shinkansen_transaction_ids == ["6f11ea4d"]
    assert notification.payment_operator_metadata == {"batch_payment_id": "74493480"}
    assert notification.shinkansen_delivered_at == "2025-08-19T19:12:53Z"


def test_load_notification_without_specific_class():
    notification = load_notification(
        notification_type="account_report", currency="CLP", entries=[]
    )
    assert type(notification) is notifications.Notification
    assert notification.notification_type == "account_report"
    assert notification.content["entries"] == []


def test_verify_notification_message():
    key = new_rsa_key()
    certificate = new_certificate(key)
    body = notification_json(notification_type="payin")
    signature = jws.sign(body, key, certificate)
    message = notifications.NotificationMessage.from_json(body)
    assert (
        message.header.shinkansen_message_id == "0421c147-1d4a-484c-b855-9dcd8b9b67d9"
    )

    message.verify(signature, [certificate], SHINKANSEN, RECEIVER)
    with pytest.raises(notifications.UnexpectedReceiver):
        message.verify(
            signature, [certificate], SHINKANSEN, FinancialInstitution("SOMEONE_ELSE")
        )

    altered_body = notification_json(notification_type="payin", amount="1")
    altered_message = notifications.NotificationMessage.from_json(altered_body)
    with pytest.raises(jws.InvalidSignature):
        altered_message.verify(signature, [certificate], SHINKANSEN, RECEIVER)
