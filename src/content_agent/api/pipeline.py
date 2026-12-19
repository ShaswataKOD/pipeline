import asyncio

from content_agent.api.analytics import preprocess_analytics_data
from content_agent.api.client import api
from content_agent.api.match_service import Match
from content_agent.api.storage import MatchDataStorage
from content_agent.logging.logger import logger
from content_agent.validators.validation_service import validate_match_data


async def main() -> None:
    """Fetch, preprocess, and save the latest match analytics."""
    try:
        result = await Match.fetch_latest_match_analytics()
        preprocessed_data = preprocess_analytics_data(result)
        validation_report, validated_data = validate_match_data(preprocessed_data)
        MatchDataStorage.save_validation_report(validation_report.to_dict())

        if validated_data is None:
            logger.error(
                "Validation failed; consolidated match data was not saved",
                extra={"match_id": validation_report.match_id},
            )
            return

        MatchDataStorage.save_match_data(validated_data)
        logger.info(
            "All match datasets fetched, validated, and saved successfully!",
            extra={"validation_status": validation_report.status},
        )
    except Exception as error:
        logger.exception(f"Data fetching pipeline failed: {error}")
        raise
    finally:
        await api.close()


if __name__ == "__main__":
    asyncio.run(main())
