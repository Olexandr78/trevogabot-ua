from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


def _csv_ints(value: str) -> frozenset[int]:
    result = set()
    for item in value.split(','):
        item = item.strip()
        if item:
            try:
                result.add(int(item))
            except ValueError:
                raise ValueError(f'ADMIN_IDS contains a non-integer value: {item!r}')
    return frozenset(result)


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv('BOT_TOKEN', '').strip()
    # ALERTS_API_KEY is the canonical secret name; keep TOKEN as a legacy fallback.
    alerts_api_token: str = (
        os.getenv('ALERTS_API_KEY', '').strip()
        or os.getenv('ALERTS_API_TOKEN', '').strip()
    )
    admin_ids: frozenset[int] = _csv_ints(os.getenv('ADMIN_IDS', ''))
    destination_chat_ids: frozenset[int] = _csv_ints(os.getenv('DESTINATION_CHAT_IDS', ''))
    database_path: str = os.getenv('DATABASE_PATH', 'data/trivoga.sqlite3')
    alert_state_path: str = os.getenv('ALERT_STATE_PATH', 'data/alert-state.json')
    run_duration_seconds: int = max(0, int(os.getenv('RUN_DURATION_SECONDS', '0')))
    default_region: str = os.getenv('DEFAULT_REGION', 'pivdenne').strip()
    poll_interval_seconds: int = max(60, int(os.getenv('POLL_INTERVAL_SECONDS', '60')))
    source_max_age_seconds: int = max(60, int(os.getenv('SOURCE_MAX_AGE_SECONDS', '300')))
    log_level: str = os.getenv('LOG_LEVEL', 'INFO').upper()
    timezone: str = os.getenv('TIMEZONE', 'Europe/Kyiv')
    dtek_schedule_enabled: bool = os.getenv('DTEK_SCHEDULE_ENABLED', 'false').lower() == 'true'


settings = Settings()
