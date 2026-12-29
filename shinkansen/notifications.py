from __future__ import annotations
import json
from .common import MessageHeader
from .received import ReceivedMessage, UnexpectedReceiver, UnexpectedSender

PAYIN = "payin"
PAYOUT_REVERSAL = "payout_reversal"
PAYOUT_METADATA = "metadata"


class Notification:
    """A notification with:

    - notification_type: The type of the notification
    - notification_id: The ID of the notification
    - content: A dict with all the fields received

    Concrete subclasses add the fields of their type"""

    def __init__(self, content: dict) -> None:
        self.notification_type = content["notification_type"]
        self.notification_id = content["notification_id"]
        self.content = content

    @classmethod
    def from_json_dict(cls, json_dict: dict) -> Notification:
        notification_class = _NOTIFICATION_CLASSES.get(
            json_dict["notification_type"], cls
        )
        return notification_class(json_dict)


class PayoutReversalNotification(Notification):
    """A payout returned by the destination bank after it was reported as ok:

    - shinkansen_notification_id: The ID assigned by Shinkansen to the notification
    - notification_date: The date of the notification
    - referenced_transaction_id: The ID you set on the payout
    - referenced_shinkansen_transaction_id: The ID assigned by Shinkansen to the payout
    - reversal_reason: The code of the reason
    - reversal_message: Human readable message explaining the reason"""

    def __init__(self, content: dict) -> None:
        super().__init__(content)
        self.shinkansen_notification_id = content.get("shinkansen_notification_id")
        self.notification_date = content.get("notification_date")
        self.referenced_transaction_id = content.get("referenced_transaction_id")
        self.referenced_shinkansen_transaction_id = content.get(
            "referenced_shinkansen_transaction_id"
        )
        self.reversal_reason = content.get("reversal_reason")
        self.reversal_message = content.get("reversal_message")


class PayinNotification(Notification):
    """Funds received in an account with:

    - notification_date: The date of the notification
    - transaction_date: The date of the transaction
    - currency: The currency of the transaction
    - amount: The amount of the transaction (string)
    - description: The description of the transaction
    - debtor: A dict with the origin of the funds
    - creditor: A dict with the destination of the funds"""

    def __init__(self, content: dict) -> None:
        super().__init__(content)
        self.notification_date = content.get("notification_date")
        self.transaction_date = content.get("transaction_date")
        self.currency = content.get("currency")
        self.amount = content.get("amount")
        self.description = content.get("description")
        self.debtor = content.get("debtor")
        self.creditor = content.get("creditor")


class PayoutMetadataNotification(Notification):
    """Extra information from the bank about one or more payouts:

    - shinkansen_transaction_ids: The IDs assigned by Shinkansen to the payouts
    - payment_operator_metadata: A dict with the information
    - shinkansen_delivered_at: The date the payouts were delivered to the bank"""

    def __init__(self, content: dict) -> None:
        super().__init__(content)
        self.shinkansen_transaction_ids = content.get("shinkansen_transaction_ids")
        self.payment_operator_metadata = content.get("payment_operator_metadata")
        self.shinkansen_delivered_at = content.get("shinkansen_delivered_at")


_NOTIFICATION_CLASSES = {
    PAYIN: PayinNotification,
    PAYOUT_REVERSAL: PayoutReversalNotification,
    PAYOUT_METADATA: PayoutMetadataNotification,
}


class NotificationMessage(ReceivedMessage):
    """A notification message with:

    - header: The header of the message
    - notifications: A list of notifications contained in the message
    """

    def __init__(
        self,
        header: MessageHeader,
        notifications: list[Notification],
        original_json: str = None,
    ) -> None:
        super().__init__(header, original_json)
        self.notifications = notifications

    @classmethod
    def from_json(cls, json_string: str) -> NotificationMessage:
        """Returns a message from a JSON string"""
        document = json.loads(json_string)["document"]
        return cls(
            header=MessageHeader.from_json_dict(document["header"]),
            notifications=[
                Notification.from_json_dict(n) for n in document["notifications"]
            ],
            original_json=json_string,
        )
