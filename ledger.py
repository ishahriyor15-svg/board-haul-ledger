from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class HaulSummary:
    items_total_base: float
    shipping_base: float
    subtotal_base: float
    total_target: float
    limit_target: float
    remaining_to_limit: float
    exceeded_by: float

    @property
    def is_over_limit(self) -> bool:
        return self.exceeded_by > 0


def calculate_haul(
    item_prices: Iterable[float],
    shipping: float = 0.0,
    rate: float = 1.0,
    duty_free_limit: float = 0.0,
    include_shipping_in_limit: bool = True,
) -> HaulSummary:
    if rate <= 0:
        raise ValueError("Currency rate must be greater than 0.")
    if shipping < 0:
        raise ValueError("Shipping cost cannot be negative.")
    if duty_free_limit < 0:
        raise ValueError("Duty-free limit cannot be negative.")

    prices = [float(p) for p in item_prices]
    if any(p < 0 for p in prices):
        raise ValueError("Item price cannot be negative.")

    items_total_base = round(sum(prices), 2)
    shipping_base = round(float(shipping), 2)
    subtotal_base = round(items_total_base + shipping_base, 2)

    counted_base = subtotal_base if include_shipping_in_limit else items_total_base
    counted_target = counted_base * rate
    total_target = round(subtotal_base * rate, 2)
    limit_target = round(float(duty_free_limit), 2)

    diff = round(limit_target - counted_target, 2)
    remaining_to_limit = max(diff, 0.0)
    exceeded_by = max(round(-diff, 2), 0.0)

    return HaulSummary(
        items_total_base=items_total_base,
        shipping_base=shipping_base,
        subtotal_base=subtotal_base,
        total_target=total_target,
        limit_target=limit_target,
        remaining_to_limit=remaining_to_limit,
        exceeded_by=exceeded_by,
    )


def load_prices_from_json(path: Path) -> list[float]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("JSON file must contain a list of numbers, e.g. [45.0, 60.0].")
    result: list[float] = []
    for item in data:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValueError("Price entries must be numeric values.")
        result.append(float(item))
    return result


def format_summary(summary: HaulSummary, base_currency: str, target_currency: str) -> str:
    lines = [
        f"Items ({base_currency}): {summary.items_total_base:.2f}",
        f"Shipping ({base_currency}): {summary.shipping_base:.2f}",
        f"Subtotal ({base_currency}): {summary.subtotal_base:.2f}",
        f"Total ({target_currency}): {summary.total_target:.2f}",
        f"Limit ({target_currency}): {summary.limit_target:.2f}",
    ]
    if summary.is_over_limit:
        lines.append(f"Status: OVER LIMIT by {summary.exceeded_by:.2f} {target_currency}")
    else:
        lines.append(f"Status: within limit, {summary.remaining_to_limit:.2f} {target_currency} remaining")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate parcel/order total with exchange rate, shipping, and duty-free limit."
    )
    parser.add_argument(
        "--prices",
        nargs="+",
        type=float,
        default=[],
        help="List of item prices, e.g. --prices 45 60 25.5",
    )
    parser.add_argument(
        "--prices-file",
        type=Path,
        help="Path to JSON file containing item prices",
    )
    parser.add_argument("--shipping", type=float, default=0.0, help="Shipping cost")
    parser.add_argument("--rate", type=float, default=1.0, help="Exchange rate")
    parser.add_argument("--limit", type=float, default=0.0, help="Duty-free threshold")
    parser.add_argument(
        "--exclude-shipping-from-limit",
        action="store_true",
        help="Exclude shipping from the duty-free limit check",
    )
    parser.add_argument("--base-currency", default="USD", help="Base currency code")
    parser.add_argument("--target-currency", default="USD", help="Target currency code")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    prices = list(args.prices)
    if args.prices_file:
        prices.extend(load_prices_from_json(args.prices_file))

    if not prices:
        parser.error("Provide prices via --prices or --prices-file.")

    summary = calculate_haul(
        item_prices=prices,
        shipping=args.shipping,
        rate=args.rate,
        duty_free_limit=args.limit,
        include_shipping_in_limit=not args.exclude_shipping_from_limit,
    )
    print(format_summary(summary, args.base_currency, args.target_currency))


if __name__ == "__main__":
    main()
