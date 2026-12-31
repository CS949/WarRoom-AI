import os

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from services.database import decisions_collection


load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)


def reserve_analysis():

    daily_limit = int(
        os.getenv("DAILY_ANALYSIS_LIMIT", "5")
    )

    if daily_limit <= 0:
        return False

    today = datetime.now(
        timezone.utc
    ).date().isoformat()

    collection = decisions_collection.database[
        "analysis_limits"
    ]

    # Create today's usage counter if needed
    try:

        collection.update_one(
            {"_id": today},
            {
                "$setOnInsert": {
                    "count": 0
                }
            },
            upsert=True
        )

    except DuplicateKeyError:
        pass

    # Reserve one analysis without exceeding the limit
    result = collection.find_one_and_update(
        {
            "_id": today,
            "count": {"$lt": daily_limit}
        },
        {
            "$inc": {"count": 1}
        },
        return_document=ReturnDocument.AFTER
    )

    return result is not None
