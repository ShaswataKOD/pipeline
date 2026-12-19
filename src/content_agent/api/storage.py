import json
from pathlib import Path
from typing import Any

from content_agent.logging.logger import logger


class MatchDataStorage:
    DATA_DIR = Path("data")

    @staticmethod
    def save_json(filename: str, data: Any) -> None:
        """Save Python data as a formatted JSON file."""
        MatchDataStorage.DATA_DIR.mkdir(parents=True, exist_ok=True)
        file_path = MatchDataStorage.DATA_DIR / filename

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        logger.info(f"Successfully saved: {file_path.resolve()}")

    @staticmethod
    def save_match_data(result: dict[str, Any]) -> None:
        """Save match, player, team, and event data into separate files."""
        MatchDataStorage.save_json("team_analytics.json", result["team_analytics"])
        MatchDataStorage.save_json("match_data.json", result["match_data"])
        MatchDataStorage.save_json("players.json", result["player_analytics"])
        MatchDataStorage.save_json("events.json", result["events"])

    @staticmethod
    def save_validation_report(report: dict[str, Any]) -> None:
        """Save the deterministic validation report."""
        MatchDataStorage.save_json("validation_report.json", report)
