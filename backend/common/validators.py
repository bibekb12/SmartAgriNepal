import re
from decimal import Decimal

from django.core.exceptions import ValidationError

NEPAL_MOBILE_REGEX = re.compile(r"^(?:\+977|977)?9[678]\d{8}$")


def validate_soil_ph(value: float | Decimal) -> None:
    """Validate soil pH is within the physical 0.0 - 14.0 scale."""
    ph = Decimal(str(value))
    if ph < Decimal("0.0") or ph > Decimal("14.0"):
        raise ValidationError("Soil pH must be between 0.0 and 14.0.")


def validate_positive_decimal(value: Decimal, field_label: str = "Value") -> None:
    """Ensure measurements such as area, weight, or price are strictly positive."""
    if value <= Decimal("0"):
        raise ValidationError(f"{field_label} must be greater than zero.")


def validate_nepal_phone(value: str) -> None:
    """Validate Nepali mobile numbers (e.g., 98XXXXXXXX or +97798XXXXXXXX)."""
    cleaned = value.strip().replace(" ", "").replace("-", "")
    if not NEPAL_MOBILE_REGEX.match(cleaned):
        raise ValidationError(
            "Enter a valid Nepali mobile number (e.g., 98XXXXXXXX or +97798XXXXXXXX)."
        )


def validate_ph_range(min_ph: Decimal, max_ph: Decimal) -> None:
    """Validate that a crop's minimum pH does not exceed its maximum pH."""
    validate_soil_ph(min_ph)
    validate_soil_ph(max_ph)
    if min_ph > max_ph:
        raise ValidationError("Minimum pH cannot be greater than maximum pH.")
