
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

API_URL = os.getenv("HINDSIGHT_API_URL")
API_KEY = os.getenv("HINDSIGHT_API_KEY")
BANK_ID = os.getenv("HINDSIGHT_BANK_ID")


def get_client():
    if not API_URL or not API_KEY or not BANK_ID:
        raise ValueError("Hindsight configuration missing in .env")

    return Hindsight(
        base_url=API_URL,
        api_key=API_KEY
    )


def format_failure(failure):
    if isinstance(failure, dict):
        return "\n".join(
            f"{key}: {value}" for key, value in failure.items()
        )
    return str(failure)


def retain_experience(failure, recovery_action, verified_outcome):
    if not recovery_action or not verified_outcome:
        raise ValueError("Recovery action and verified outcome are required")

    content = (
        f"Failure:\n{format_failure(failure)}\n"
        f"Recovery action:\n{recovery_action}\n"
        f"Verified outcome:\n{verified_outcome}"
    )

    client = get_client()

    try:
        client.retain(
            bank_id=BANK_ID,
            content=content,
            context="Verified refund failure and recovery experience"
        )
        return {"success": True, "message": "Experience stored successfully"}
    finally:
        client.close()


def recall_experiences(failure):
    client = get_client()

    try:
        result = client.recall(
            bank_id=BANK_ID,
            query=format_failure(failure)
        )
        return [memory.text for memory in result.results]
    finally:
        client.close()


def reflect_on_experiences(failure):
    client = get_client()

    try:
        response = client.reflect(
            bank_id=BANK_ID,
            query=(
                "Analyze previous verified refund recovery experiences "
                "related to this failure:\n"
                f"{format_failure(failure)}\n"
                "Identify useful recovery lessons. Do not assume that "
                "a previous outcome guarantees the current outcome. "
                "Always verify the current refund status."
            )
        )
        return response.text
    finally:
        client.close()
