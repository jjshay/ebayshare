# eBay Share Intake — Project Brief

## At a glance

| Field | Value |
|---|---|
| Portfolio area | Commerce operations |
| Repository | [jjshay/ebayshare](https://github.com/jjshay/ebayshare) |
| Status | Source available; runtime not revalidated in this documentation review |
| Evidence review | 2026-09-11; [commit 304884c](https://github.com/jjshay/ebayshare/tree/304884c6094449d0b454824cfb8e0375cc42fe26) |

## Problem and intended value

Mobile art intake requires a connected photo, description, SKU, and inventory record.

The intended value is a repeatable workflow whose inputs, transformations, and outputs can be inspected. Use the evidence below to distinguish implementation from business outcomes.

## Architecture and data flow

Mobile photo or text → Claude listing draft → sequential SKU → Drive image → Sheets row.

```mermaid
flowchart LR
    N0["Mobile photo or text"]
    N1["Claude listing draft"]
    N2["sequential SKU"]
    N3["Drive image"]
    N4["Sheets row"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
```

## Implementation evidence

| Source | Reading purpose |
|---|---|
| [main.py](../main.py) | Application entry point, interface, or integration boundary. |
| [claude_gen.py](../claude_gen.py) | Implementation component supporting the data flow described above. |
| [google_services.py](../google_services.py) | Implementation component supporting the data flow described above. |
| [sku.py](../sku.py) | Implementation component supporting the data flow described above. |

The links above point to the current repository. The review reference identifies the version used to prepare this brief.

## Setup and operation

Use the existing [README](../README.md) for setup and operating commands. Configuration and dependency references: [requirements.txt](../requirements.txt), [.env.example](../.env.example).

Start with sample or fixture inputs. Where external services are involved, configure a test account and check the distinction between a local preview, a generated artifact, and a remote write. Credentials and operational datasets are environment-specific.

## Validation and outcomes

**Review result:** Repository tree and referenced source reviewed. Existing application tests, hosted deployments, paid providers, and external mutations were not re-run in this documentation review.

No conventional test suite was identified in the reviewed repository tree; validation should begin with the next improvement below.

The source implements the workflow described above. No new revenue, accuracy, conversion, or production-uptime result is asserted by this documentation update.

Documentation itself is checked by `python3 scripts/check_project_docs.py`; that check validates this structure and its source references, not application behavior.

## Decisions and limitations

Drive and Sheets simplify operations, but multi-service writes can partially succeed and need reconciliation.

Keep provider-dependent observations dated and separate from deterministic transformations. State which assumptions a demonstration uses and which integrations it actually exercises.

## Interview talking points

- **Problem and product judgment:** Explain why this workflow mattered to its intended operator: Mobile art intake requires a connected photo, description, SKU, and inventory record.
- **Technical walkthrough:** Trace one concrete input through this sequence: Mobile photo or text → Claude listing draft → sequential SKU → Drive image → Sheets row.
- **Engineering tradeoff:** Drive and Sheets simplify operations, but multi-service writes can partially succeed and need reconciliation.
- **Evidence and ownership:** Open the source links above, identify the specific design or implementation decisions you personally drove, and distinguish AI-assisted implementation from measured operating results.
- **What comes next:** Test interrupted uploads and repeated submissions before claiming exactly-once inventory creation.

## Next improvements

Test interrupted uploads and repeated submissions before claiming exactly-once inventory creation.

Record any follow-up result with a date, exact command or evaluation method, input scope, observed output, and limitations. Update `project.json` alongside this brief.

## Related projects

- [Mobile HTML Lister](https://github.com/jjshay/ebay-lister) — Commerce operations.
- [eBay Listing Automation](https://github.com/jjshay/ebay-listing-automation) — Commerce operations.
- [Gauntlet Gallery Storefront](https://github.com/jjshay/gauntlet-gallery-theme) — Commerce operations.
- [Google Workspace Automation Library](https://github.com/jjshay/google-apps-scripts) — Commerce operations.
- [Multi-Model Listing Engine](https://github.com/jjshay/js-ecommerce-engine) — Commerce operations.

Some related repositories require authorized GitHub access.
