# RevenueGuard

Open RevenueGuard.html in a modern browser. No install, server, API keys or network required. All seven demo customers and their transactions are fictional.

## Demonstrate the workflow

1. Open Orbit Labs. 1.5 million calls less a million included leaves 500,000 extra calls. At 5 paise each, that adds ₹25,000 to a ₹50,000 base fee. The invoice only covers the base. The customer paid ₹45,000, leaving another ₹5,000 open.
2. Change usage to 1600000. Expected charges rise to ₹80,000. Save the scenario and approve the draft. Use the Approved filter to find it again. Reopen it to undo approval.
3. Inspect Lumen Data for overbilling and excess payment. Export review downloads all invoices as CSV. Save workspace downloads a JSON snapshot including approval times. Reimport that file to resume. Reloading without saving loses changes.

## Connect an existing pipeline

This is an independent downstream application inspired by [KennyHc's Close the Books project](https://github.com/KennyHc/hackathon-claude). That project's matching engine, models, competition rankings and data are separate. No upstream code or models are bundled. The bridge reads its integration/run.py output format. This app does not infer matches from raw bank statements.

Run with Python 3.10+ inside this folder.

    python3 bridge.py contracts.json submission.csv review.json

Import review.json in the app. For an actual pipeline run substitute the path to integration/out/<phase>/submission.csv.gz and supply your own contracts.json with corresponding item IDs. Use a new output filename each run. Only use one entity's positive INR customer receipts. Currency and direction cannot be inferred from these columns. Check upstream allocation totals and exception flags manually. Unrelated IDs and non-item rows are counted and skipped. Repeated transaction IDs on the same item are rejected. The bridge replaces existing payments and clears approvals.

## Data and scope

Use contracts.json as the ledger template, example.json as the result. Each record covers one invoice period. id maps to item_id. base, bill, price and payments[].amount are integer paise. included and usage are whole API calls. price is per additional call. Pipeline CSV amount is in rupees. Multiple allocations per invoice are summed. Use only trusted data. Imported approval timestamps are editable, not authenticated.

Expected = base + max(usage − included, 0) × price. The chart caps collected cash at the lower of billed and expected per invoice. The outstanding metric uses actual invoiced balances, including any overbilling. Correct billing discrepancies before chasing payments. Cards and export cover the full ledger regardless of table filters.

This rules-based prototype has no PDF parser, LLM, tax handling, multi-currency conversion, bank connection or outbound messaging. Drafts are templates. Edits model scenarios and leave source files untouched.

## Tests

- node test_logic.cjs runs headless calculation and state checks with a minimal DOM stub (Node 20+).
- For the browser test, install Playwright with python3 -m pip install playwright and python3 -m playwright install chromium, then run python3 test_demo.py. It covers editing, review, CSV download, gzip import and a mobile viewport.
