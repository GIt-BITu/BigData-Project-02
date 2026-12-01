from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from citysense.analytics.daily_aqi import run_daily_aqi_job
from citysense.config import load_settings


def main() -> None:
    report_day = datetime.now(timezone.utc).date()
    count = run_daily_aqi_job(load_settings(), report_day)
    print(f"Updated {count} district AQI reports for {report_day.isoformat()}.")


if __name__ == "__main__":
    main()
