import csv
import io
from decimal import Decimal, InvalidOperation

from django.db import transaction

from apps.crops.models import Crop
from common.validators import validate_positive_decimal

from .models import Market, MarketPrice


def import_market_prices_csv(file_obj, user) -> dict:
    decoded = file_obj.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))

    required_cols = {"market_name", "district", "crop_name", "price_per_unit"}
    if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
        raise ValueError(
            "CSV must include columns: market_name, district, crop_name, price_per_unit (optional: unit)."
        )

    created_count = 0
    updated_count = 0
    errors = []

    with transaction.atomic():
        for row_num, row in enumerate(reader, start=2):
            market_name = (row.get("market_name") or "").strip()
            district = (row.get("district") or "").strip()
            crop_name = (row.get("crop_name") or "").strip()
            unit = (row.get("unit") or MarketPrice.Unit.KG).strip().lower()
            raw_price = (row.get("price_per_unit") or "").strip()

            if not (market_name and district and crop_name and raw_price):
                errors.append({"row": row_num, "error": "Missing required field."})
                continue

            try:
                price = Decimal(raw_price)
                validate_positive_decimal(price, "price_per_unit")
            except (InvalidOperation, Exception):
                errors.append({"row": row_num, "error": f"Invalid price '{raw_price}'."})
                continue

            if unit not in MarketPrice.Unit.values:
                errors.append({"row": row_num, "error": f"Invalid unit '{unit}'."})
                continue

            market = Market.objects.filter(
                name__iexact=market_name,
                district__iexact=district,
                is_active=True,
            ).first()
            if not market:
                errors.append(
                    {"row": row_num, "error": f"Market '{market_name}' in '{district}' not found."}
                )
                continue

            crop = Crop.objects.filter(name__iexact=crop_name).first()
            if not crop:
                errors.append({"row": row_num, "error": f"Crop '{crop_name}' not found."})
                continue

            _, created = MarketPrice.objects.update_or_create(
                market=market,
                crop=crop,
                unit=unit,
                defaults={"price_per_unit": price, "updated_by": user},
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

    return {
        "created": created_count,
        "updated": updated_count,
        "errors": errors,
    }