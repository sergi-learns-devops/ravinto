import pytest
from starlette.requests import Request

from app.common.exceptions import RateLimitException
from app.common.rate_limit import SlidingWindowRateLimiter, resolve_client_ip


def make_request(host: str, path: str = "/api/auth/login", xff: str | None = None) -> Request:
    headers = [(b"x-forwarded-for", xff.encode())] if xff else []
    return Request({
        "type": "http",
        "method": "POST",
        "path": path,
        "raw_path": path.encode(),
        "headers": headers,
        "client": (host, 4242),
        "scheme": "http",
        "server": ("testserver", 80),
        "query_string": b"",
    })


def test_direct_client_is_keyed_by_peer_address():
    assert resolve_client_ip(make_request("203.0.113.9")) == "203.0.113.9"


def test_forwarded_header_is_ignored_from_untrusted_peer():
    request = make_request("203.0.113.9", xff="198.51.100.1")
    assert resolve_client_ip(request) == "203.0.113.9"


def test_trusted_proxy_uses_the_right_most_untrusted_hop():
    request = make_request("127.0.0.1", xff="10.0.0.2, 198.51.100.7")
    assert resolve_client_ip(request) == "198.51.100.7"


def test_spoofed_left_hop_behind_a_trusted_proxy_is_ignored():
    # A proxy that appends leaves client-supplied values to the left of the real hop.
    request = make_request("127.0.0.1", xff="203.0.113.55, 198.51.100.1")
    assert resolve_client_ip(request) == "198.51.100.1"


def test_malformed_forwarded_value_falls_back_to_the_peer_address():
    request = make_request("127.0.0.1", xff="not-an-ip")
    assert resolve_client_ip(request) == "127.0.0.1"


async def test_limiter_counts_each_forwarded_client_separately():
    limiter = SlidingWindowRateLimiter(limit=2, window_seconds=60)

    for _ in range(2):
        await limiter(make_request("127.0.0.1", xff="198.51.100.7"))

    with pytest.raises(RateLimitException):
        await limiter(make_request("127.0.0.1", xff="198.51.100.7"))

    # Another client behind the same proxy still has its own budget.
    await limiter(make_request("127.0.0.1", xff="198.51.100.8"))
