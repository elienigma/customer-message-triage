# Score report (tuned model only)

30 held-out test cases (15 standard, 15 hard), temperature 0, system prompt from `data/system_prompt.txt`.

The evaluation tool's own `report.md` showed an untuned-model column with no data, because no base-model
predictions were supplied in that run. It is left out here so the repository does not show an invalid comparison.

| Measure | All 30 | Standard (15) | Hard (15) |
|---|---|---|---|
| Valid JSON in the right shape | 100% | 100% | 100% |
| Only the JSON, no extra text | 100% | 100% | 100% |
| Category correct | 90% | 93% | 87% |
| Urgency correct | 100% | 100% | 100% |
| needs_human correct | 100% | 100% | 100% |
| needs_human recall | 100% | 100% | 100% |
| needs_human precision | 100% | 100% | 100% |
| All three fields correct | 90% | 93% | 87% |

Urgency confusion (gold->answer): high->high: 13, low->low: 4, medium->medium: 13

## Wrong answers (3 of 30, all category)

| Case | Slice | Gold | Predicted |
|---|---|---|---|
| E015 | standard | general_enquiry, medium, false | payment_billing, medium, false |
| E017 | hard | delivery, medium, true | refund_return, medium, true |
| E019 | hard | refund_return, low, false | general_enquiry, low, false |
