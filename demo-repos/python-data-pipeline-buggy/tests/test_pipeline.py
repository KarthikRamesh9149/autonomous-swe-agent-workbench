import pytest

from pipeline import duplicate_customers, parse_rows


def test_parse_simple_csv():
    rows = parse_rows("customer,revenue,created_at\nAcme,10.5,2026-01-01T00:00:00")
    assert rows[0]["customer"] == "Acme"
    assert rows[0]["revenue"] == 10.5


def test_duplicate_customers_expected_behavior():
    rows = [{"customer": "Acme"}, {"customer": "Acme"}]
    assert duplicate_customers(rows) == {"Acme"}


def test_null_revenue_should_be_rejected():
    with pytest.raises(ValueError):
        parse_rows("customer,revenue,created_at\nAcme,,2026-01-01T00:00:00")
