from shinkansen import jws
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives import serialization

from jwcrypto.jwk import JWK
from jwcrypto.jws import JWS

import datetime
import json
import pytest
import sys


@pytest.fixture
def certificate_and_key_pem_files(tmp_path):
    """
    Returns a tuple of file paths with certificate and key file. The key file
    is encrypted with the password b"test-password".
    """
    certificate_file = tmp_path / "cert.pem"
    key_file = tmp_path / "key.pem"
    key = new_rsa_key()
    certificate = new_certificate(key)
    with open(key_file, "wb") as f:
        f.write(
            key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.BestAvailableEncryption(
                    b"test-password"
                ),
            )
        )
    with open(certificate_file, "wb") as f:
        f.write(certificate.public_bytes(serialization.Encoding.PEM))
    return (certificate_file, key_file)


def new_rsa_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def new_certificate(key: rsa.RSAPrivateKey) -> x509.Certificate:
    return (
        x509.CertificateBuilder()
        .subject_name(
            x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "localhost")])
        )
        .issuer_name(
            x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "localhost")])
        )
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.utcnow())
        .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=365))
        .sign(key, SHA256())
    )


def with_altered_signature(detached_jws: str) -> str:
    header, signature = detached_jws.split("..")
    first_character = "B" if signature[0] == "A" else "A"
    return f"{header}..{first_character}{signature[1:]}"


def sign_with_x5c(payload: str, key: rsa.RSAPrivateKey, x5c) -> str:
    signer = JWS(payload)
    signer.add_signature(
        JWK.from_pyca(key),
        protected={"alg": "PS256", "b64": False, "crit": ["b64"], "x5c": x5c},
    )
    serialized = json.loads(signer.serialize())
    return f"{serialized['protected']}..{serialized['signature']}"


def test_jws_sign_returns_detached_signature():
    key = new_rsa_key()
    certificate = new_certificate(key)
    signature = jws.sign("test", key, certificate)
    assert ".." in signature


def test_jws_sign_mismatched_key():
    key = new_rsa_key()
    wrong_key = new_rsa_key()
    certificate = new_certificate(key)
    with pytest.raises(jws.KeyMismatch):
        jws.sign("test", wrong_key, certificate)


def test_verify_detached_valid_signature():
    key = new_rsa_key()
    certificate = new_certificate(key)
    signature = jws.sign("test", key, certificate)
    jws.verify_detached("test", signature, [certificate])


def test_verify_invalid_signature_content_changed():
    key = new_rsa_key()
    certificate = new_certificate(key)
    signature = jws.sign("test", key, certificate)
    with pytest.raises(jws.InvalidSignature):
        jws.verify_detached("modifiedtest", signature, [certificate])


def test_verify_invalid_signature_jws_changed():
    key = new_rsa_key()
    certificate = new_certificate(key)
    signature = jws.sign("test", key, certificate)
    with pytest.raises(jws.InvalidSignature):
        jws.verify_detached("test", with_altered_signature(signature), [certificate])


def test_verify_non_whitelisted_certificate():
    key = new_rsa_key()
    certificate = new_certificate(key)
    signature = jws.sign("test", key, certificate)
    expected_certificate = new_certificate(key)
    with pytest.raises(jws.CertificateNotWhitelisted):
        jws.verify_detached("test", signature, [expected_certificate])


def test_private_key_and_cert_from_pem_file(certificate_and_key_pem_files):
    certificate_file, key_file = certificate_and_key_pem_files
    key = jws.private_key_from_pem_file(key_file, password=b"test-password")
    certificate = jws.certificate_from_pem_file(certificate_file)
    jws.verify_detached("test", jws.sign("test", key, certificate), [certificate])


@pytest.mark.parametrize("detached_jws", [None, "", "garbage", "a..b", "ñ..ñ"])
def test_verify_malformed_jws(detached_jws):
    certificate = new_certificate(new_rsa_key())
    with pytest.raises(jws.InvalidJWS):
        jws.verify_detached("test", detached_jws, [certificate])


@pytest.mark.parametrize("x5c", [[], ["%%%"], ["AAAA"], [5], "abc", {"0": 1}])
def test_verify_malformed_certificate(x5c):
    key = new_rsa_key()
    signature = sign_with_x5c("test", key, x5c)
    with pytest.raises(jws.InvalidJWS):
        jws.verify_detached("test", signature, [new_certificate(key)])


def test_verify_rejects_embedded_payload():
    key = new_rsa_key()
    certificate = new_certificate(key)
    protected, signature = jws.sign("signed", key, certificate).split("..")
    embedded = json.dumps(
        {"payload": "signed", "protected": protected, "signature": signature}
    )
    with pytest.raises(jws.InvalidJWS):
        jws.verify_detached("forged", embedded, [certificate])
    with pytest.raises(jws.InvalidSignature):
        jws.verify_detached(None, embedded, [certificate])


def test_private_key_from_pem_file_accepts_text_password(certificate_and_key_pem_files):
    _, key_file = certificate_and_key_pem_files
    key = jws.private_key_from_pem_file(key_file, "test-password")
    assert isinstance(key, rsa.RSAPrivateKey)


def test_cli_verifies_signature_with_trailing_newline(
    certificate_and_key_pem_files, tmp_path, monkeypatch, capsys
):
    certificate_file, key_file = map(str, certificate_and_key_pem_files)
    payload_file = tmp_path / "payload.json"
    payload_file.write_text("test")
    jws_file = tmp_path / "signature.jws"
    payload_args = ["--payload", str(payload_file)]
    key_args = ["--key", key_file, "--password", "test-password"]

    sign_args = ["jws", "sign", certificate_file, *key_args, *payload_args]
    monkeypatch.setattr(sys, "argv", sign_args)
    jws.main()
    jws_file.write_text(capsys.readouterr().out)

    verify_args = ["jws", "verify", certificate_file, "--jws", str(jws_file)]
    monkeypatch.setattr(sys, "argv", verify_args + payload_args)
    jws.main()
