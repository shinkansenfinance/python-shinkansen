from __future__ import annotations
import json
import os
import requests
from typing import Tuple, Union
from .common import *
from .jws import sign, rsa, x509
from . import responses

PayoutResponse = responses.PayoutResponse  # for backwards compatibility
PayoutMessageHeader = MessageHeader  # for backwards compatibility


class PayoutDebtor:
    """The debtor (origin) of a payout with:

    - name: The name of the debtor
    - identification: The ID of the debtor
    - financial_institution: The financial institution of the debtor
    - account: The account of the debtor
    - account_type: The type of account of the debtor
    - email: The email of the debtor
    """

    def __init__(
        self,
        name: str,
        identification: PersonId,
        financial_institution: FinancialInstitution,
        account: str,
        account_type: str,
        email: str,
    ) -> None:
        self.name = name
        self.identification = identification
        self.financial_institution = financial_institution
        self.account = account
        self.account_type = account_type
        self.email = email


class Address:
    """A physical address with the following fields, all of them optional:

    - street_name: The name of the street
    - town_name: The name of the town or city
    - country_code: The ISO 3166-1 alpha-2 code of the country
    - building_number: The number of the building or house
    - country_subdivision: The state, province or region
    - postal_code: The postal or ZIP code
    - address_line: Additional information
    """

    def __init__(
        self,
        street_name: str = None,
        town_name: str = None,
        country_code: str = None,
        building_number: str = None,
        country_subdivision: str = None,
        postal_code: str = None,
        address_line: str = None,
    ) -> None:
        self.street_name = street_name
        self.town_name = town_name
        self.country_code = country_code
        self.building_number = building_number
        self.country_subdivision = country_subdivision
        self.postal_code = postal_code
        self.address_line = address_line


class PayoutCreditor:
    """The creditor (destination) of a payout with:

    - name: The name of the creditor
    - identification: The ID of the creditor
    - financial_institution: The financial institution of the creditor
    - account: The account of the creditor
    - account_type: The type of account of the creditor
    - email: The email of the creditor
    - address: The address of the creditor (only required by some payment rails)
    """

    def __init__(
        self,
        name: str,
        identification: PersonId,
        financial_institution: FinancialInstitution,
        account: str,
        account_type: str,
        email: str,
        address: Address = None,
    ) -> None:
        self.name = name
        self.identification = identification
        self.financial_institution = financial_institution
        self.account = account
        self.account_type = account_type
        self.email = email
        self.address = address


class PayoutUltimateCreditor:
    """The party a payout is meant for, when it doesn't own the creditor account:

    - name: The name of the ultimate creditor
    - identification: The ID of the ultimate creditor
    - email: The email of the ultimate creditor
    """

    def __init__(self, name: str, identification: PersonId, email: str) -> None:
        self.name = name
        self.identification = identification
        self.email = email


class PayoutTransaction:
    """A payout transaction with:

    - transaction_id: The ID of the transaction (UUID string)
    - currency: The currency of the transaction
    - amount: The amount of the transaction (string)
    - description: The description of the transaction
    - execution_date: The date the transaction should preferably be executed
    - debtor: The debtor of the transaction
    - creditor: The creditor of the transaction
    - ttl: The date after which an undelivered transaction is rejected (optional)
    - ultimate_creditor: The party the payout is meant for, when it doesn't own
      the creditor account (optional)

    Amounts can be strings or decimals. Dates can be ISO8601 strings or datetimes
    with a timezone.
    """

    def __init__(
        self,
        currency: str,
        amount: Union[str, Decimal],
        description: str,
        debtor: PayoutDebtor,
        creditor: PayoutCreditor,
        execution_date: Union[str, datetime] = None,
        transaction_id: str = None,
        reference_number: str = None,
        tracking_key: str = None,
        payment_purpose_category: str = "default",
        payment_rail: str = "default",
        execution_mode: str = "default",
        po_connection: str = "default",
        ttl: Union[str, datetime] = None,
        ultimate_creditor: PayoutUltimateCreditor = None,
    ) -> None:
        self.transaction_type = "payout"
        self.transaction_id = transaction_id or random_uuid()
        self.currency = currency
        self.amount = amount
        self.description = description
        self.execution_date = execution_date or now_as_isoformat()
        self.debtor = debtor
        self.creditor = creditor
        self.reference_number = reference_number
        self.tracking_key = tracking_key
        self.payment_purpose_category = payment_purpose_category
        self.payment_rail = payment_rail
        self.execution_mode = execution_mode
        self.po_connection = po_connection
        self.ttl = ttl
        self.ultimate_creditor = ultimate_creditor


class PayoutHttpResponseError:
    """An error in the payout sync response with:

    - error_code: The error code
    - error_message: Human-readable error message
    """

    def __init__(self, error_code: str, error_message: str) -> None:
        self.error_code = error_code
        self.error_message = error_message

    def __str__(self) -> str:
        return f"{self.error_code} ({self.error_message})"

    def __repr__(self) -> str:
        return f"PayoutHttpResponseError({self.error_code}, {self.error_message})"


class PayoutHttpResponse:
    """The http response received right after posting a payout message, with:
    - http_status_code: The HTTP code of the response
    - transaction ids: A dict mapping transaction ids to Shinkansen's transaction id
    - errors: A list of `PayoutHttpResponseError`s
    """

    def __init__(
        self,
        http_status_code: int,
        transaction_ids: dict[str, str],
        errors: list[PayoutHttpResponseError],
    ) -> None:
        self.http_status_code = http_status_code
        self.transaction_ids = transaction_ids
        self.errors = errors

    def __str__(self) -> str:
        return f"{self.http_status_code} transaction_ids={self.transaction_ids} errors={self.errors}"

    def __repr__(self) -> str:
        return f"PayoutHttpResponse({self.http_status_code}, {self.transaction_ids}, {self.errors})"

    @classmethod
    def from_http_response(cls, response: requests.Response) -> PayoutHttpResponse:
        """Return a PayoutSyncResponse from a HTTP response"""
        if response.status_code in (200, 409):
            return PayoutHttpResponse(
                http_status_code=response.status_code,
                errors=[],
                transaction_ids={
                    t["transaction_id"]: t["shinkansen_transaction_id"]
                    for t in response.json()["transactions"]
                },
            )
        elif response.status_code == 400:
            try:
                return PayoutHttpResponse(
                    http_status_code=response.status_code,
                    transaction_ids={},
                    errors=[
                        PayoutHttpResponseError(e["error_code"], e["error_message"])
                        for e in response.json()["errors"]
                    ],
                )
            except requests.exceptions.JSONDecodeError:
                pass  # go to the catch-all at the end
        # Catch all:
        return PayoutHttpResponse(
            http_status_code=response.status_code, transaction_ids={}, errors=[]
        )


class PayoutMessage:
    """A payout message with:

    - header: The header of the message
    - transactions: A list of transactions contained in the message
    """

    def __init__(
        self, header: PayoutMessageHeader, transactions: list[PayoutTransaction]
    ) -> None:
        self.header = header
        self.transactions = transactions

    def as_json(self) -> str:
        """Returns the message as a JSON object"""
        return json.dumps(
            {"document": self},
            default=to_json_value,
        )

    @classmethod
    def from_json(cls, json_string: str) -> "PayoutMessage":
        """Return a message from a JSON string"""
        json_dict = json.loads(json_string)
        return cls(
            header=PayoutMessageHeader.from_json_dict(json_dict["document"]["header"]),
            transactions=[
                cls._transaction_from_json_dict(t)
                for t in json_dict["document"]["transactions"]
            ],
        )

    @classmethod
    def _transaction_from_json_dict(cls, json_dict: dict) -> PayoutTransaction:
        creditor = json_dict["creditor"]
        return PayoutTransaction(
            currency=json_dict["currency"],
            amount=json_dict["amount"],
            description=json_dict.get("description"),
            reference_number=json_dict.get("reference_number"),
            tracking_key=json_dict.get("tracking_key"),
            payment_purpose_category=json_dict.get("payment_purpose_category"),
            payment_rail=json_dict.get("payment_rail"),
            execution_mode=json_dict.get("execution_mode"),
            po_connection=json_dict.get("po_connection"),
            debtor=PayoutDebtor(**cls._party_fields(json_dict["debtor"])),
            creditor=PayoutCreditor(
                **cls._party_fields(creditor),
                address=creditor.get("address") and Address(**creditor["address"]),
            ),
            execution_date=json_dict.get("execution_date"),
            transaction_id=json_dict["transaction_id"],
            ttl=json_dict.get("ttl"),
            ultimate_creditor=cls._optional_ultimate_creditor(
                json_dict.get("ultimate_creditor")
            ),
        )

    @classmethod
    def _party_fields(cls, json_dict: dict) -> dict:
        identification = json_dict.get("identification")
        financial_institution = json_dict.get("financial_institution")
        return {
            "name": json_dict["name"],
            "identification": identification
            and PersonId.from_json_dict(identification),
            "financial_institution": financial_institution
            and FinancialInstitution.from_json_dict(financial_institution),
            "account": json_dict.get("account"),
            "account_type": json_dict.get("account_type"),
            "email": json_dict["email"],
        }

    @classmethod
    def _optional_ultimate_creditor(cls, json_dict: dict):
        if json_dict is None:
            return None
        return PayoutUltimateCreditor(
            name=json_dict["name"],
            identification=PersonId.from_json_dict(json_dict["identification"]),
            email=json_dict["email"],
        )

    @property
    def id(self) -> str:
        """Returns the ID of the message"""
        return self.header.message_id

    def signature(
        self,
        certificate_private_key: rsa.RSAPrivateKey,
        certificate: x509.Certificate,
    ) -> str:
        return sign(self.as_json(), certificate_private_key, certificate)

    def sign_and_send(
        self,
        certificate_private_key: rsa.RSAPrivateKey,
        certificate: x509.Certificate,
        api_key: str = None,
        base_url: str = None,
        session: requests.Session = None,
    ) -> Tuple[str, PayoutHttpResponse]:
        """Signs the message and sends it to the Shinkansen API"""
        signature = self.signature(certificate_private_key, certificate)
        return (signature, self.send(signature, api_key, base_url, session))

    def send(
        self,
        signature: str,
        api_key: str = None,
        base_url: str = None,
        session: requests.Session = None,
    ) -> PayoutHttpResponse:
        """Sends the message to the Shinkansen API"""
        base_url = base_url or SHINKANSEN_API_V1_BASE_URL
        api_key = api_key or os.environ.get("SHINKANSEN_API_KEY")
        if not api_key:
            raise ShinkansenException(
                "No api_key argument and SHINKANSEN_API_KEY not found in env"
            )
        http = session if session is not None else requests
        response = http.post(
            url=f"{base_url}/messages/payouts",
            data=self.as_json(),
            headers={
                "Content-Type": "application/json",
                "Shinkansen-Api-Key": api_key,
                "Shinkansen-JWS-Signature": signature,
            },
        )
        return PayoutHttpResponse.from_http_response(response)
