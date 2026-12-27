from decimal import Decimal

from apps.crops.models import Crop, CropRecommendation, CropRequirement


def recommend_crops(*, user, soil_type: str, soil_ph: Decimal, season: str, irrigation: bool, farm_id=None):
    soil_norm = soil_type.strip().lower()
    season_norm = season.strip().lower()

    crops = Crop.objects.filter(is_active=True).prefetch_related("requirements")
    scored = []

    for crop in crops:
        requirements = list(crop.requirements.all())
        effective_season = crop.season

        best_score = Decimal("0.00")
        reasons = []

        if requirements:
            for req in requirements:
                score = Decimal("0.00")
                req_reasons = []

                if req.soil_type.strip().lower() == soil_norm:
                    score += Decimal("40.00")
                    req_reasons.append(f"matches {req.soil_type} soil")

                if req.min_ph <= soil_ph <= req.max_ph:
                    score += Decimal("30.00")
                    req_reasons.append(f"pH {soil_ph} in range {req.min_ph}-{req.max_ph}")

                req_season = (req.season or effective_season).lower()
                if req_season in (season_norm, Crop.Season.YEAR_ROUND):
                    score += Decimal("20.00")
                    req_reasons.append(f"suitable for {season_norm}")

                if req.irrigation_req == irrigation:
                    score += Decimal("10.00")
                    req_reasons.append("irrigation matches")

                if score > best_score:
                    best_score = score
                    reasons = req_reasons
        else:
            if effective_season in (season_norm, Crop.Season.YEAR_ROUND):
                best_score = Decimal("50.00")
                reasons = [f"suitable for {season_norm} (no strict soil rule)"]

        if best_score > Decimal("0.00"):
            scored.append(
                {
                    "crop": crop,
                    "match_score": best_score,
                    "reason": "; ".join(reasons) if reasons else "General match",
                }
            )

    scored.sort(key=lambda item: item["match_score"], reverse=True)

    records = [
        CropRecommendation.objects.create(
            user=user,
            farm_id=farm_id,
            soil_type=soil_type,
            soil_ph=soil_ph,
            season=season_norm,
            irrigation=irrigation,
            crop=item["crop"],
            match_score=item["match_score"],
            reason=item["reason"],
        )
        for item in scored[:10]
    ]
    return records