import asyncio

from content_agent.api.analytics import preprocess_analytics_data
from content_agent.api.client import api
from content_agent.api.match_service import Match
from content_agent.api.storage import MatchDataStorage
from content_agent.logging.logger import logger


async def main() -> None:
    """Fetch, preprocess, and save the latest match analytics."""
    try:
        result = await Match.fetch_latest_match_analytics()
        preprocessed_data = preprocess_analytics_data(result)
        MatchDataStorage.save_match_data(preprocessed_data)
        logger.info("All match datasets fetched and saved successfully!")
    except Exception as error:
        logger.exception(f"Data fetching pipeline failed: {error}")
        raise
    finally:
        await api.close()


if __name__ == "__main__":
    asyncio.run(main())
