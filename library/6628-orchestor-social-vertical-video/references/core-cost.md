# Quote the cost before submitting

1. Start with the catalog for model-backed work. Run `orc image models get MODEL --json`, `orc video models get MODEL --json`, `orc tts models get MODEL --json`, or `orc music models get MODEL --json` and read `data.model.pricing`. On MCP, use the matching catalog tool. Select the rate for the actual operation and settings. Multiply by the billable count, duration, or characters and apply any minimums and rounding. For a rate per 1,000 characters, divide the billable character count by 1,000 before multiplying.

   ```bash
   orc image models get gpt-image-2.6 --json
   orc video models get seedance-2.5 --json
   orc tts models get qwen-audio-3.0-tts --json
   orc music models get lyria-3-pro --json
   ```

2. For dedicated operations, use the price source in the skill's cost gate. For filters, use `estimate.credits` or `estimate.usd` from `orc video filter check`. For timeline renders, use `estimated_credits` or `estimated_usd` from `orc timeline plan`. Run those preflights without `--dry-run` to get the quote. Media imports are free. If a catalog rate is missing, use the documented rate for the operation. If a required rate is still unavailable, report it and pause.
3. Add subtotals and state the job count, unit rate, total in the workspace billing unit (USD or credits), and approximate time if known. Include a separate line for each rate. Use `--dry-run` to preview the exact request. The preview contains no price.

The alpha command `orc estimate MODEL --input '<json>'` is optional if your account has it. A `404` means it is unavailable. Use the catalog price.

Wait for an explicit yes before starting a paid job. If the user already asked you to proceed or supplied a budget that covers the quote, proceed within that authorization for the current session. For exactly one explicitly requested image costing at most 2 credits, you may proceed and state the price at delivery.

In an unattended run, proceed only within a stated budget. Otherwise report the quote and stop. Track cumulative spend against the budget before each paid follow-up. Never retry a failed paid job with a different model unless the user agrees. On `402`, stop and tell the user to check available credits or workspace plan.
