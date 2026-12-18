import asyncio
from typing import Any

from content_agent.api.client import api
from content_agent.logging.logger import logger


class Match:
    @staticmethod
    async def fetch_league_data() -> dict[str, Any]:
        """Fetch LaLiga information."""
        try:
            response = await api.client.get("/leagues")
            response.raise_for_status()

            leagues = response.json()["data"]["leagues"]
            laliga = next(
                (
                    league
                    for league in leagues
                    if league["name"] == "LaLiga"
                    and league["country_code"] == "ESP"
                ),
                None,
            )

            if not laliga:
                raise ValueError("LaLiga not found")

            return laliga
        except Exception as error:
            logger.error(f"Failed to fetch league data: {error}")
            raise

    @staticmethod
    async def fetch_league_matches() -> list[dict[str, Any]]:
        """Fetch matches from the current LaLiga season."""
        try:
            response = await api.client.get(
                "/leagues/l_0ErfuF/matches",
                params={"season": "2026/2027", "status": "all"},
            )
            response.raise_for_status()
            return response.json()["data"]["matches"]
        except Exception as error:
            logger.error(f"Failed to fetch league matches: {error}")
            raise

    @staticmethod
    async def fetch_barcelona_matches() -> list[dict[str, Any]]:
        """Find all Barcelona matches and sort newest first."""
        matches = await Match.fetch_league_matches()
        barcelona_matches = [
            match
            for match in matches
            if (
                "barcelona" in match["home_team"]["name"].lower()
                or "barcelona" in match["away_team"]["name"].lower()
            )
        ]
        barcelona_matches.sort(key=lambda match: match["time_utc"], reverse=True)
        return barcelona_matches

    @staticmethod
    async def fetch_match_events(match_id: str) -> dict[str, Any]:
        """Fetch events for a particular match."""
        try:
            response = await api.client.get(f"/matches/{match_id}/events")
            response.raise_for_status()
            return response.json()["data"]
        except Exception as error:
            logger.error(f"Failed to fetch events for {match_id}: {error}")
            raise

    @staticmethod
    async def fetch_latest_match_analytics() -> dict[str, Any]:
        """Fetch analytics for the latest completed Barcelona match."""
        matches = await Match.fetch_barcelona_matches()
        completed_matches = [
            match for match in matches if match["status"] == "finished"
        ]
        if not completed_matches:
            raise ValueError("No completed Barcelona matches found")

        latest_match = completed_matches[0]
        match_id = latest_match["id"]
        logger.info(f"Fetching analytics for match: {match_id}")

        try:
            team_response, player_response, events = await asyncio.gather(
                api.client.get(f"/matches/{match_id}/advanced"),
                api.client.get(f"/matches/{match_id}/advanced/players"),
                Match.fetch_match_events(match_id),
            )
            team_response.raise_for_status()
            player_response.raise_for_status()

            result = {
                "match": latest_match,
                "team_analytics": team_response.json()["data"],
                "player_analytics": player_response.json()["data"],
                "events": events,
            }
            logger.info(f"Successfully fetched analytics for {match_id}")
            return result
        except Exception as error:
            logger.error(f"Failed to fetch match analytics: {error}")
            raise
