"""Validate ALB-signed ES256 user claims; never trust unsigned identity headers."""
import base64
import json
import re
import ssl
import threading
import time
import urllib.request

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature


class InvalidClaims(ValueError):
    pass


def demand(ok):
    if not ok:
        raise InvalidClaims("invalid signed identity")


def decode(value):
    demand(re.fullmatch(r"[A-Za-z0-9_-]+={0,2}", value) is not None)
    return base64.b64decode(value.rstrip("=") + "=" * (-len(value.rstrip("=")) % 4), altchars=b"-_", validate=True)


def object_from(value):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            demand(k not in result)
            result[k] = v
        return result
    result = json.loads(decode(value), object_pairs_hook=unique)
    demand(isinstance(result, dict))
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class AlbKeys:
    def __init__(self, region):
        demand(region == "us-east-1")
        self.host = f"https://public-keys.auth.elb.{region}.amazonaws.com/"
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
                                                 urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        self.cache = {}
        self.lock = threading.Lock()

    def __call__(self, kid):
        demand(re.fullmatch(r"[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}", kid))
        with self.lock:
            cached = self.cache.get(kid)
            if cached and cached[0] > time.monotonic():
                return cached[1]
            # Reject arbitrary key URLs; fixed AWS regional host, no redirects/proxy.
            with self.opener.open(self.host + kid, timeout=3) as response:
                demand(response.status == 200)
                body = response.read(8193)
            demand(len(body) <= 8192)
            key = serialization.load_pem_public_key(body)
            demand(isinstance(key, ec.EllipticCurvePublicKey) and isinstance(key.curve, ec.SECP256R1))
            if len(self.cache) >= 16:
                self.cache.clear()
            self.cache[kid] = (time.monotonic() + 300, key)
            return key


class AlbVerifier:
    def __init__(self, signer, issuer, client, region="us-east-1", keys=None, clock=time.time):
        self.signer, self.issuer, self.client = signer, issuer, client
        self.keys, self.clock = keys or AlbKeys(region), clock

    def verify(self, token):
        try:
            demand(isinstance(token, str) and 1 <= len(token) <= 16384)
            head, body, sig = token.split(".")
            header = object_from(head)
            demand(header.get("alg") == "ES256" and header.get("signer") == self.signer and
                   header.get("iss") == self.issuer and header.get("client") == self.client)
            kid = header.get("kid")
            demand(isinstance(kid, str) and re.fullmatch(r"[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}", kid))
            exp = header.get("exp")
            demand((type(exp) is int or isinstance(exp, str) and re.fullmatch(r"[0-9]{1,12}", exp)) and int(exp) > self.clock())
            raw = decode(sig)
            demand(len(raw) == 64)
            key = self.keys(kid)
            demand(isinstance(key, ec.EllipticCurvePublicKey) and isinstance(key.curve, ec.SECP256R1))
            key.verify(encode_dss_signature(int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big")),
                       (head + "." + body).encode("ascii"), ec.ECDSA(hashes.SHA256()))
            claims = object_from(body)
            demand(int(exp) > self.clock())
            sub = claims.get("sub")
            demand(isinstance(sub, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", sub))
            return sub
        except Exception:
            raise InvalidClaims("invalid signed identity") from None
