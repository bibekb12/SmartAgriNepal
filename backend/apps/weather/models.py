from django.db import models


class WeatherRecord(models.Model):
    location = models.CharField(max_length=120, db_index=True)
    normalized_location = models.CharField(max_length=120, db_index=True)
    country = models.CharField(max_length=10, default="NP")
    lat = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    lon = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    temp_c = models.DecimalField(max_digits=5, decimal_places=2)
    feels_like_c = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity = models.PositiveSmallIntegerField()
    rainfall_mm = models.DecimalField(max_digits=6, decimal_places=2, default="0.00")
    wind_speed_mps = models.DecimalField(max_digits=5, decimal_places=2, default="0.00")
    condition = models.CharField(max_length=80)
    description = models.CharField(max_length=160, blank=True)
    icon = models.CharField(max_length=20, blank=True)
    forecast_json = models.JSONField(default=list, blank=True)
    fetched_at = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ["-fetched_at"]
        indexes = [
            models.Index(fields=["normalized_location", "-fetched_at"]),
        ]

    def __str__(self):
        return f"{self.location}: {self.temp_c}°C ({self.fetched_at:%Y-%m-%d %H:%M})"