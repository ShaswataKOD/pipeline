"""Compatibility entry point for fetching and saving match analytics."""

import asyncio
from typing import Any

from content_agent.api.analytics import preprocess_analytics_data
from content_agent.api.match_service import Match as MatchService
from content_agent.api.pipeline import main
from content_agent.api.storage import MatchDataStorage

__all__ = ["Match", "MatchDataStorage", "main"]


class Match(MatchService):
    @staticmethod
    async def preprocess_analytics_data(data: dict[str, Any]) -> dict[str, Any]:
        """Preprocess analytics data, retaining the former async interface."""
        return preprocess_analytics_data(data)


if __name__ == "__main__":
    asyncio.run(main())
