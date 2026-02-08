from tip.normalize import canonicalize, detect_type


def test_detect_type():
    assert detect_type("8.8.8.8") == "ip"
    assert detect_type("Example.COM") == "domain"
    assert detect_type("https://example.com/a") == "url"
    assert detect_type("a" * 64) == "sha256"


def test_canonicalize():
    assert canonicalize("Example.COM.", "domain") == "example.com"
    assert canonicalize("8.8.8.8", "ip") == "8.8.8.8"
