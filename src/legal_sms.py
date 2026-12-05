"""Legal-tech SMS policy and a small Infrai transport."""

from dataclasses import dataclass
import os
import time
from typing import Any

import requests


@dataclass(frozen=True)
class MatterMessage:
    matter_id: str
    phone: str
    event: str
    document_name: str = ""
    deadline: str = ""


APPROVED = {
    "signed_document": ("ACME", "Your signed document {document_name} for matter {matter_id} is ready."),
    "deadline_follow_up": ("ACME", "Matter {matter_id} has a deadline on {deadline}. Please review it."),
}


def choose_message(message: MatterMessage) -> dict[str, Any]:
    """Select one approved signature/template pair for a matter event."""
    if message.event not in APPROVED:
        raise ValueError("event is not approved for SMS delivery")
    signature, template = APPROVED[message.event]
    values = {
        "matter_id": message.matter_id,
        "document_name": message.document_name,
        "deadline": message.deadline,
    }
    return {
        "to": message.phone,
        "signature": signature,
        "template_vars": values,
        "text": template.format(**values),
    }


class InfraiError(RuntimeError):
    def __init__(self, error: dict[str, Any], status: int):
        super().__init__(error.get("message") or error.get("code") or "Infrai request rejected")
        self.error = error
        self.status = status


class InfraiSms:
    def __init__(self, key: str | None = None, session: requests.Session | None = None):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.session = session or requests.Session()
        self.base_url = "https://api.infrai.cc"

    def send_batch(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        # The call-site idiom is: InfraiSms().send_batch([...])
        payload = {"messages": messages}
        for attempt in range(4):
            response = self.session.request(
                "POST",
                f"{self.base_url}/v1/sms/batch/send",
                headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
                json=payload,
                timeout=20,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                if response.status_code == 429 and attempt < 3:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after else 2**attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(envelope.get("error", {}), response.status_code)
            return envelope.get("data", {})
        raise InfraiError({"message": "retry budget exhausted"}, 429)


def deliver_matter_message(client: InfraiSms, message: MatterMessage) -> dict[str, Any]:
    return client.send_batch([choose_message(message)])
