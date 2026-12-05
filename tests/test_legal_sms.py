import pytest

from src.legal_sms import MatterMessage, choose_message


def test_signed_delivery_uses_approved_signature_and_variables() -> None:
    result = choose_message(
        MatterMessage("MAT-1042", "+15550001111", "signed_document", "settlement.pdf")
    )
    assert result["signature"] == "ACME"
    assert result["template_vars"]["matter_id"] == "MAT-1042"
    assert "settlement.pdf" in result["text"]


def test_unapproved_event_cannot_be_sent() -> None:
    with pytest.raises(ValueError):
        choose_message(MatterMessage("MAT-1042", "+15550001111", "intake"))
