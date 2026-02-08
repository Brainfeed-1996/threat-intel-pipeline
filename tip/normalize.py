from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlparse

from .models import IocType

DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)"
    r"(?:\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*$"
)
SHA256_RE = re.compile(r"^[A-Fa-f0-9]{64}$")


def detect_type(value: str) -> IocType | None:
    v = value.strip()
    if not v:
        return None

    # sha256
    if SHA256_RE.fullmatch(v):
        return "sha256"

    # url
    if v.startswith("http://") or v.startswith("https://"):
        return "url"

    # ip
    try:
        ipaddress.ip_address(v)
        return "ip"
    except ValueError:
        pass

    # domain
    if DOMAIN_RE.fullmatch(v.lower()):
        return "domain"

    return None


def canonicalize(value: str, t: IocType) -> str:
    v = value.strip()
    if t == "domain":
        return v.lower().rstrip(".")
    if t == "url":
        p = urlparse(v)
        # normalize scheme/host, keep path/query
        host = (p.hostname or "").lower()
        return f"{p.scheme.lower()}://{host}{p.path or ''}{('?' + p.query) if p.query else ''}"
    if t == "ip":
        return str(ipaddress.ip_address(v))
    if t == "sha256":
        return v.lower()
    return v
