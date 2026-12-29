# Shinkansen Python Helpers

How to use:

After installing python-shinkansen (e.g: `pip install python-shinkansen`) you
can use our high level helpers to build messages, send messages and validate
received messages:

## Sending Payouts

### Building a payout message

```python
from shinkansen import payouts, common

message = payouts.PayoutMessage(
  header=payouts.PayoutMessageHeader(
    sender=common.FinancialInstitution("YOUR-ID-IN-SHINKANSEN"),
    receiver=common.SHINKANSEN,
  ),
  transactions=[
    payouts.PayoutTransaction(
      currency=common.CLP,
      amount="1000",
      description="Test transaction",
      tracking_key="AAA123467", #Optional
      reference_number = "1234567", #Optional
      payment_purpose_category = "default", #Optional
      payment_rail = "default", #Optional
      execution_mode = "default", #Optional
      po_connection = "default", #Optional
      debtor=payouts.PayoutDebtor(
        name="Test Debtor",
        identification=common.PersonId("CLID", "111111111-1"),
        financial_institution=common.FinancialInstitution("ID_OF_ORIGIN_BANK"),
        account="123456",
        account_type=common.CURRENT_ACCOUNT,
        email="origin@example.org"
      ),
      creditor=payouts.PayoutCreditor(
        name="Test Creditor",
        identification=common.PersonId("CLID", "22222222-2"),
        financial_institution=common.FinancialInstitution("ID_OF_DESTINATION_BANK"),
        account="123456",
        account_type=common.CASH_ACCOUNT,
        email="destination@example.org"
      )
    )
  ]
)
```

### Converting to JSON

```python
message_as_json = message.as_json()
```

### Creating from JSON

```python
same_message = payouts.PayoutMessage.from_json(message_as_json)
```

### Signing a message

```python
import os
from shinkansen import jws
# Load RSA key and certificate from file system, password from env var.
private_key = jws.private_key_from_pem_file("/path/to/privatekey.pem",
  password=os.getenv('PRIVATE_KEY_PASSWORD'))
public_cert = jws.certificate_from_pem_file("/path/to/certificate.pem")
# You can also use jws.private_key_from_pem_bytes() and
# jws.certificate_from_pem_bytes() if you prefer to load everything from env
# vars or somewhere else.

signature = message.signature(private_key, public_cert)
```

Note that the RSA-PSS signature is non-deterministic, so you might not get the
same signature for the same message on every invocation. As long as you
don't modify the message, any of those signatures will be valid.

### Send a message and get the http response

```python
api_key = os.getenv("SHINKANSEN_API_KEY")
payout_http_response = message.send(
    signature, api_key
    #, base_url=https://dev.shinkansen.finance/v1 if you don't want to hit production
)

print(f"HTTP Response Status: {payout_http_response.http_status_code}")
for error in payout_http_response.errors:
    print(f"Error code {error.error_code}: {error.error_message}")
for transaction in message.transactions:
    original_tx_id = transaction.transaction_id
    shinkansen_tx_id = payout_http_response.transaction_ids[original_tx_id]
    print(f"Our id: {original_tx_id} - Shinkansen id: {shinkansen_tx_id}")
```

You can also sign and send on one call:

```python
signature, payout_http_response = message.sign_and_send(
    signature, private_key, public_cert, api_key
)
print(f"HTTP Response Status: {payout_http_response.http_status_code}")
for error in payout_http_response.errors:
    print(f"Error code {error.error_code}: {error.error_message}")
for transaction in message.transaction:
    original_tx_id = transaction.transaction_id
    shinkansen_tx_id = payout_http_response.transaction_ids[original_tx_id]
    print(f"Our id: {original_tx_id} - Shinkansen id: {shinkansen_tx_id}")
```

### Send through a proxy

Pass a `requests.Session` to `send()` or `sign_and_send()` to route only the
Shinkansen API requests through a proxy, without changing the rest of your
process traffic:

```python
import requests

session = requests.Session()
session.proxies = {"https": "http://user:password@proxy.example.com:8080"}
payout_http_response = message.send(signature, api_key, session=session)
```

### Query sent transactions

If you miss a webhook, ask for the status or the response of a transaction:

```python
from shinkansen.transactions import ApiError, TransactionQueries

queries = TransactionQueries(api_key)
try:
    print(queries.status(shinkansen_tx_id)) # "ok", "error" or "pending"
    # Or using your own id: queries.status_by_transaction_id(original_tx_id)
    print(queries.response(shinkansen_tx_id).response_status)
    for item in queries.list(shinkansen_transaction_status="pending", limit=100):
        print(item["transaction"]["transaction_id"])
except ApiError as error:
    # e.g: 404 if the transaction doesn't exist or has no response yet
    print(error.http_status_code, error.raw_body)
```

### Handle errors, duplicates and timeouts

- `errors` lists the validation errors, with the `transaction_id` of each one.
  Other failures (e.g: a wrong API key) have no list: read `raw_body` instead.
- A `409` status means Shinkansen already knows the message. If you were sending
  the same message again, treat it as a success. If `rejected_transaction_ids`
  is not empty, the message repeats transactions from another message and the
  listed ones were **not** created: send them in a new message, keeping the same
  `transaction_id`. If a payout already exists, Shinkansen rejects it instead of
  paying it twice.
- Requests time out after 60 seconds, or the `timeout` you pass to `send()` or
  `sign_and_send()`. After a timeout, send the same message object again: it
  keeps its `message_id`, so payouts are not duplicated.

## Sending Payins

### Building a payin message

```python
from shinkansen import payins, common

message = payins.PayinMessage(
  header=common.MessageHeader(
    sender=common.FinancialInstitution("YOUR-ID-IN-SHINKANSEN"),
    receiver=common.SHINKANSEN,
  ),
  transactions=[
    payins.PayinTransaction(
      payin_type=payins.INTERACTIVE_PAYMENT,
      currency=common.CLP,
      amount="1000",
      description="Test transaction",
      creditor=payins.PayinCreditor(
        name="Test Creditor",
        identification=common.PersonId("CLID", "111111111-1"),
        financial_institution=common.FinancialInstitution("ID_OF_DESTINATION_BANK"),
        account="123456",
        account_type=common.CURRENT_ACCOUNT,
        email="destination@example.org"
      )
    )
  ]
)
```

### Converting to JSON

```python
message_as_json = message.as_json()
```

### Creating from JSON

```python
same_message = payins.PayinMessage.from_json(message_as_json)
```

### Signing a message

```python
import os
from shinkansen import jws
# Load RSA key and certificate from file system, password from env var.
private_key = jws.private_key_from_pem_file("/path/to/privatekey.pem",
  password=os.getenv('PRIVATE_KEY_PASSWORD'))
public_cert = jws.certificate_from_pem_file("/path/to/certificate.pem")
# You can also use jws.private_key_from_pem_bytes() and
# jws.certificate_from_pem_bytes() if you prefer to load everything from env
# vars or somewhere else.

signature = message.signature(private_key, public_cert)
```

Note that the RSA-PSS signature is non-deterministic, so you might not get the
same signature for the same message on every invocation. As long as you
don't modify the message, any of those signatures will be valid.

### Send a message and get the http response

```python
api_key = os.getenv("SHINKANSEN_API_KEY")
payin_http_response = message.send(
    signature, api_key
    #, base_url=https://dev.shinkansen.finance/v1 if you don't want to hit production
)

print(f"HTTP Response Status: {payin_http_response.http_status_code}")
for error in payin_http_response.errors:
    print(f"Error code {error.error_code}: {error.error_message}")
for transaction in message.transaction:
    original_tx_id = transaction.transaction_id
    shinkansen_tx_id = payin_http_response.transaction_ids[original_tx_id]
    print(f"Our id: {original_tx_id} - Shinkansen id: {shinkansen_tx_id}")
```

You can also sign and send on one call:

```python
signature, payin_http_response = message.sign_and_send(
    signature, private_key, public_cert, api_key
)
print(f"HTTP Response Status: {payin_http_response.http_status_code}")
for error in payin_http_response.errors:
    print(f"Error code {error.error_code}: {error.error_message}")
for transaction in message.transaction:
    original_tx_id = transaction.transaction_id
    shinkansen_tx_id = payin_http_response.transaction_ids[original_tx_id]
    print(f"Our id: {original_tx_id} - Shinkansen id: {shinkansen_tx_id}")
```

### Send through a proxy

Pass a `requests.Session` to `send()` or `sign_and_send()` to route only the
Shinkansen API requests through a proxy, without changing the rest of your
process traffic:

```python
import requests

session = requests.Session()
session.proxies = {"https": "http://user:password@proxy.example.com:8080"}
payin_http_response = message.send(signature, api_key, session=session)
```

## Validate Shinkansen Responses

When Shinkansen calls you back (using your webhook), you need to parse it and:

### Loading from JSON

```python
from shinkansen import responses
json_data = raw_http_body_from_web_framework()
response_message = responses.ResponseMessage.from_json(json_data)


```

### Verifying a Response is genuine

```python
from shinkansen import common, jws
# We'll verify the message comes from Shinkansen (by verifying the signature)
jws_signature = request_header_from_web_framework("Shinkansen-JWS-Signature")
shinkansen_public_certs = [
    jws.certificate_from_pem_file("/path/to/certificate_1.pem"),
    jws.certificate_from_pem_file("/path/to/certificate_2.pem")
]
# ...Or use jws.certificate_from_pem_bytes() if you use env vars for the
# certificate contents


# We'll verify the message was intended for us
# (by looking at the receiver header field)
expected_receiver = common.FinancialInstitution("YOUR-ID-IN-SHINKANSEN")

try:
    response_message.verify(
        jws_signature, shinkansen_public_certs,
        sender=common.SHINKANSEN, receiver=expected_receiver
    )
except jws.InvalidJWS:
    print("The JWS signature is malformed")
except jws.InvalidSignature:
    print("The JWS signature doesn't match the contents")
except jws.CertificateNotWhitelisted:
    print("The JWS signature doesn't match the Shinkansen certificates")
except (responses.UnexpectedSender, responses.UnexpectedReceiver):
    print("The signature is OK, but the message wasn't intended for us")
```

### Reading the response

```python
print(response_message.header.message_id) # Use for idempotency handling
print(response_message.header.creation_date)
for transaction_response in response_message.responses:
    print(transaction_response.transaction_type)
    # -> e.g: "payout" for a response to a payout transaction
    # The response class will match the transaction type. So you'll get a
    # shinkansen.responses.PayoutResponse for a payout transaction and a
    # shinkansen.responses.PayinResponse for a payin transaction.
    print(transaction_response.transaction_id)
    print(transaction_response.shinkansen_transaction_id)
    print(transaction_response.shinkansen_transaction_status)
    # ->  Either "ok" or "error"
    print(transaction_response.shinkansen_transaction_message)
    print(transaction_response.response_status)
    # -> More specific error codes
    #   (see API docs at https://docs.shinkansen.tech/reference/)
    print(transaction_response.response_message)
```

# Development

With poetry:

    $ poetry install
    $ poetry shell

Install pre-commit hooks:

    $ pre-commit install

Run tests:

    $ poetry run pytest

## Publish a new version

PyPI publishing:

- Bump versions in `pyproject.toml` and `shinkansen/__init__.py`
- Add & commit
- Tag as `vX.Y.Z`

      $ git tag vX.Y.Z

- Push

      $ git push origin main vX.Y.Z

- Then run:

      $ poetry build
      $ poetry publish

(You need to run `poetry config http-basic.pypi __token__ $PYPI_TOKEN` first for
`poetry publish` to work.)

## Troubleshooting

If `poetry install` fails on MacOS, it's likely due to the cryptography library
trying to be built from source. The right fix is to figure out why it's trying
to build the library from source instead of downloading a binary wheel. But,
this could be a workaround to build from source:

$ brew install rust
$ brew install openssl
$ env LDFLAGS="-L$(brew --prefix openssl)/lib" CFLAGS="-I$(brew --prefix openssl)/include" poetry install
