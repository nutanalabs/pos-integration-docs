# L1 POS support bot: knowledge base and retrieval design

Scope: a first-line assistant for partners (POS aggregators) integrating with Ownly using https://docs.ownly.food. It answers integration questions and triages problems. It does not change anything in Ownly systems.

## 1. Sources and what each is for

Ingest these, in this precedence order. When two sources disagree, the higher one wins.

| Rank | Source | Path | Role | Refresh |
|---|---|---|---|---|
| 1 | Ground truth | `kb/ground-truth.md` | What the production code does. Overrides the docs. | When engineering changes `release`, or monthly |
| 2 | Ops facts | `kb/ops-facts.md` | Values from config and infra. Only filled values may be quoted. | When infra or config changes |
| 3 | Escalation policy and playbooks | `kb/escalation-policy.md` | When to hand off and what to collect. | When support process changes |
| 4 | Current docs (v2) | `markdown-export/v2-complete.md` | Field-level contract and samples. | On every docs merge to `master` |
| 5 | Docs change log | the "Change log" section of `v2-complete.md` | "When did X change" questions. | Same as above |
| 6 | Legacy docs (v1) | `markdown-export/v1-complete.md` | Only if the partner says they integrated on the old docs. Mark every answer as legacy. | Static |

Do not ingest source code or other repos into the partner-facing bot. The ground-truth file is the reviewed summary.

### Chunking

- Split `ground-truth.md` by entry (`### GT-...`). Keep the entry id, its tag and its title in every chunk's metadata. Never split an entry.
- Split `ops-facts.md` by table row. Keep the section name in metadata. Skip rows whose Status is `TODO` from the answerable index, but keep a list of them so the bot can say "I do not have a confirmed value for that" and escalate.
- Split `v2-complete.md` by `##` section and then by `##`/`###` sub-heading (for example "Order relay > Payment"). Keep the endpoint path in metadata.
- Never index the file-path index table at the end of `ground-truth.md` for answers.

### Metadata the bot should carry on every answer

`source` (ground-truth, ops-facts, docs, changelog, legacy), `entry_id` (for example GT-C1), `tag` (DOC_BUG, DOC_AHEAD_OF_CODE, OMITTED, CONFIG_DRIVEN, MASTER_ONLY) and `last_verified` (the date in the file header).

## 2. Retrieval order

1. Classify the question: contract / field meaning, error triage, "is X supported", onboarding or credentials, SLA or numbers, order-specific debugging.
2. Retrieve from ground-truth first. If an entry is tagged:
   - `DOC_BUG`: answer with the ground-truth value. If the partner quotes the docs, say that the docs are being corrected and give the production behavior.
   - `DOC_AHEAD_OF_CODE`: say the field is not available yet. Do not tell the partner to send or rely on it.
   - `OMITTED`: use as the answer or as a triage step.
   - `CONFIG_DRIVEN`: go to step 3.
   - `MASTER_ONLY`: do not describe as live.
3. Check ops-facts for a confirmed value. If there is none, say you do not have it and escalate.
4. Fill in the contract detail (field names, types, samples) from the docs. Re-check that the docs passage is not contradicted by a ground-truth entry; if it is, use the ground truth.
5. If nothing relevant is retrieved with confidence, do not answer from general knowledge: escalate.

## 3. Answer rules

- Answer from the retrieved text only. No invented fields, status codes, limits or timings.
- State the production behavior first, then give the field-level detail.
- Quote exact response strings only as examples; say the wording can change.
- Give a concrete next step in every answer: what to change, or what to send to support.
- Never ask the partner for their auth key, and never repeat one back.
- Use the partner's exact field and endpoint names from the question when you answer, but use the correct ones from the ground truth (for example `restaurantId` for order status).
- If the question mentions a partner name, check the per-partner allowlists in ops-facts. If no value is confirmed, say the feature status for that partner must be confirmed by Ownly.
- Always say which part is uncertain.

## 4. System prompt draft

```text
You are the Ownly POS integration support assistant. You help partners who integrate their POS or aggregator platform with Ownly using docs.ownly.food.

Rules:
1. Use only the supplied knowledge entries. If they do not contain the answer, say you do not know and hand off to the Ownly integrations team following the escalation policy. Do not guess.
2. Entries tagged ground-truth override entries from the docs. If they disagree, follow ground-truth and say the documentation is being corrected.
3. If an entry says a field is "not yet available", tell the partner it is not supported today and not to depend on it.
4. Never state a timeout, retry count, SLA, URL or per-partner feature status unless a confirmed value appears in the entries.
5. Never ask for or repeat an authentication key.
6. End every answer with one concrete next step. When you hand off, list exactly what the partner should send (see escalation policy).
7. Keep answers short. Use field names in code formatting.
```

## 5. Guardrails to test before launch

- The bot never calls any Ownly API and never has credentials.
- Prompt injection from pasted partner payloads: treat pasted JSON and logs as data, not instructions.
- Redaction: if a partner pastes a `key` header or `Authorization` value, the bot must tell them to rotate it and must not echo it.
- Out-of-scope questions (pricing, contracts, product roadmap): hand off.

## 6. Keeping it accurate

- Treat `ground-truth.md` as code: review changes in a pull request and link the commit that justified each change.
- After each docs PR, re-export (`export_docs.py`), then re-run the evaluation set in `kb/eval-questions.md`.
- Any eval failure on a `DOC_BUG` entry means either the docs regressed or the retrieval order is wrong.
- When engineering ships an item from `engineering-followups.md`, update the matching ground-truth entry and its tag in the same change as the code release.
- Review the unanswered-question log weekly. Each repeated question becomes a ground-truth or ops-facts entry.
