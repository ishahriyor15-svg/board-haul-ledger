import json
import pytest

from ledger import calculate_haul, load_prices_from_json


def test_within_limit_normal_case():
    summary = calculate_haul(
        item_prices=[50, 30],
        shipping=20,
        rate=1.0,
        duty_free_limit=150,
    )
    assert summary.subtotal_base == 100.0
    assert summary.remaining_to_limit == 50.0
    assert summary.exceeded_by == 0.0
    assert not summary.is_over_limit


def test_exact_limit_boundary_case():
    summary = calculate_haul(
        item_prices=[100, 50],
        shipping=50,
        rate=1.0,
        duty_free_limit=200,
    )
    assert summary.remaining_to_limit == 0.0
    assert summary.exceeded_by == 0.0
    assert not summary.is_over_limit


def test_over_limit_with_exchange_rate():
    summary = calculate_haul(
        item_prices=[100, 80],
        shipping=40,
        rate=1.25,
        duty_free_limit=250,
    )
    assert summary.total_target == 275.0
    assert summary.exceeded_by == 25.0
    assert summary.is_over_limit


def test_exclude_shipping_from_limit():
    summary = calculate_haul(
        item_prices=[120],
        shipping=80,
        rate=1.0,
        duty_free_limit=150,
        include_shipping_in_limit=False,
    )
    assert summary.subtotal_base == 200.0
    assert summary.remaining_to_limit == 30.0
    assert not summary.is_over_limit


def test_negative_price_regression_raises():
    with pytest.raises(ValueError):
        calculate_haul(item_prices=[-10], shipping=0, rate=1.0, duty_free_limit=100)


def test_invalid_json_structure_raises(tmp_path):
    bad_file = tmp_path / "prices.json"
    bad_file.write_text(json.dumps({"price": 10}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_prices_from_json(bad_file)
