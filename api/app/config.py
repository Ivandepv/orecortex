from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "OreCortex API"
    debug: bool = False
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    # Override on EC2: CORS_ORIGINS='["http://your-ec2-ip:3000"]'

    # Li₂CO₃ product economics (Bacadéhuachi, Sonora — Na₂SO₄ sulfation roasting)
    li2co3_price_usd_per_t: float = 20_000.0     # Li₂CO₃ spot price (early 2026)
    lce_factor: float = 5.323                     # kg Li₂CO₃ per kg Li
    processing_cost_usd_per_ton: float = 179.0    # direct processing cost ($/t ore)
    mining_cost_usd_per_ton: float = 7.0          # open-pit mining + haulage ($/t ore)

    # K₂SO₄ co-product credit (SOP market)
    k2so4_price_usd_per_t: float = 280.0          # $/t K₂SO₄ (SOP)
    k2so4_conversion: float = 2.231               # kg K₂SO₄ per kg K (MW 174 / 2×MW 39)

    # Ancillary costs tracked in KPIs but not driving PROCESS/REJECT
    energy_cost_usd_per_kwh: float = 0.08         # natural gas equivalent ($/kWh)
    water_cost_usd_per_m3: float = 0.80

    # Simulation defaults
    batch_interval_seconds: float = 8.0
    stage_advance_seconds: float = 2.0


settings = Settings()
