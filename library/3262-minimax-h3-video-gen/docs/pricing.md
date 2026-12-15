# Pricing and Credit Evidence

The MiniMax H3 interface documentation does not publish a fixed public credit
price. Do not infer price from example values.

What is documented:

- `duration` affects billing.
- Create responses return `usage.billing_rule`, `usage.credits_reserved`, and
  `usage.user_group`.
- Reference-video duration is billable for Reference-to-Video.
- The response schema supports `per_second` billing.

Operational formula:

```text
observed task charge = account-specific billing rate × billable generated seconds
                     + any documented billable reference-video duration
```

The returned `usage` object and the EvoLink dashboard are authoritative for the
current account. Before a real call:

1. Validate the key with `GET /v1/credits`.
2. Set an explicit maximum-credit boundary.
3. Use the shortest supported duration (`5` seconds) for first verification.
4. Record `credits_reserved` and the before/after balance without exposing the
   API key.

## Dated real-call observation

On 2026-07-31, the tested EvoLink account produced the following results at the
minimum 5-second duration and `2k` quality:

| Workflow | Reference input | Reserved credits | Balance delta | Result |
|---|---|---:|---:|---|
| Text-to-Video | None | `44.2` | `44.2` | Completed |
| Image-to-Video | One start image | `44.2` | `44.2` | Completed |
| Reference-to-Video | One image only | `44.2` | `44.2` | Completed |

The three calls used `132.6` credits in total. Use `44.2 credits` only as a
dated planning estimate for the same minimum settings. Account groups, model
pricing, generated duration, or reference-video duration can change the actual
charge.

See [EvoLink pricing](https://evolink.ai/pricing) for current commercial terms.
