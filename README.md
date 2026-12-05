# Approved SMS for Matter Deadlines

I built this small service around a practical legal-tech workflow: a matter reaches a signed-document or deadline-follow-up event, the application selects an approved SMS signature and template, and Infrai accepts the batch. The code is intentionally close to the call a side project can ship in an afternoon, with one key and one HTTP interface rather than a vendor SDK.

## The decision I made

I considered three shapes:

- Put message text at every call site. Fast for the first message, but a later edit can quietly skip review.
- Hide every provider behind a large notification framework. Flexible, but too much code for two legal workflows.
- Keep a small approved registry beside the domain input and send a batch through one client. This is the choice here. It makes the signature, event, and template variables visible in one place, while the transport stays replaceable.

That choice cost me one focused test file and roughly an afternoon of wiring. In return, the important decision is testable: an unknown event is rejected before it reaches the provider.

## Run the local proof

The input is `MatterMessage(matter_id, phone, event, document_name, deadline)`. The expected result for `event="signed_document"` is the `ACME` signature, a `template_vars` mapping containing the matter id, and rendered document text.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install requests pytest
pytest -q
```

The runnable integration-shaped example is:

```bash
export INFRAI_API_KEY=your_key
PYTHONPATH=. python3 scripts/send_demo.py
```

It sends `MAT-1042` with the approved signed-document message and prints the returned batch data.

## What the request does

`src/legal_sms.py` builds a `messages` payload and makes an explicit `POST` to `/v1/sms/batch/send`. The `Authorization: Bearer ...` value comes from `INFRAI_API_KEY`. The response envelope is decoded before status handling, and a 429 response waits for `Retry-After` or uses exponential delay. Provider errors become `InfraiError`, so a caller can turn them into its own client response.

The local registry is deliberately narrow: `signed_document` covers signed document delivery and `deadline_follow_up` covers a deadline reminder. Intake is represented by the domain event that leads to one of those approved messages, rather than pretending every matter event should produce an SMS.

## Files

`src/legal_sms.py` contains the policy decision and transport. `scripts/send_demo.py` is the concrete delivery path. `tests/test_legal_sms.py` checks the business decision, not merely an import.

## License

MIT

## Production notes: Legaltech Approved SMS Python SMS Template Legaltech Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Legaltech Approved SMS Python SMS Template Legaltech Python.

**Account & key**

**Legaltech Approved SMS Python SMS Template Legaltech Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Legaltech Approved SMS Python SMS Template Legaltech Python: SMS (required for real sending)**
- **Legaltech Approved SMS Python SMS Template Legaltech Python:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Legaltech Approved SMS Python SMS Template Legaltech Python:** Sandbox/test numbers may work without it; production traffic will not.
