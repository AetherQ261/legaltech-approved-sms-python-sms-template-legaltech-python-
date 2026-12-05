from src.legal_sms import InfraiSms, MatterMessage, deliver_matter_message


def main() -> None:
    result = deliver_matter_message(
        InfraiSms(),
        MatterMessage(
            matter_id="MAT-1042",
            phone="+15550001111",
            event="signed_document",
            document_name="settlement-agreement.pdf",
        ),
    )
    print("SMS batch accepted:", result)


if __name__ == "__main__":
    main()
