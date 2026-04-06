from scraper.extractors import clean_text, extract_email, extract_phone


def test_clean_text():
    assert clean_text("  Hello   world \n") == "Hello world"


def test_extract_email():
    assert extract_email("Reach me at OWNER@Biz.com") == "owner@biz.com"
    assert extract_email("no email here") == ""


def test_extract_phone():
    assert extract_phone("Phone: 954-555-1212") == "(954) 555-1212"
    assert extract_phone("Call +1 (212) 555 7788 now") == "(212) 555-7788"
    assert extract_phone("no number") == ""
