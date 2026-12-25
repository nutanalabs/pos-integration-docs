# Engineering follow-ups found while building the L1 support knowledge base

Basis:
- Code: `pos-gateway` (`origin/release` @ `19a0d15`, `origin/master` @ `92bb053`), `order-management-service` (`origin/release` @ `a1278503`) and `restaurants-service` (`origin/release` @ `215efbf2`), spot-checked 2026-12-25 for E1, E3, E5, E6, E7, E8, E9 and E18. Other items were last code-reviewed 2026-12-04.
- Cross-service facts from `ownly-documentation` `origin/master` @ `b0a9965` (2026-12-25): PG card 2026-12-18, restaurant-app-api 2026-12-19, RS and profiles-dashboard 2026-12-18, OMS/IC 2026-12-04, feature-toggles and `taxonomy/proposed/pos-gateway.md`.
- The 30-11-2026 partner docs corrections are in pos-integration-docs PR 27, still open on 2026-12-26, so docs.ownly.food does not have them. Below, "docs already say" means PR 27, not the live site.

Priority: P1 causes partner-visible failures or silent data loss; P2 causes confusion or workarounds; P3 cleanup.

---

## E1 (P1) PR 27 would mark `itemDiscounts` "Not yet available", but the code sends it
- Evidence: PG `applyItemDiscount` (`transformers/item_discount.go`) is on `release` since 2026-12-10 and on `master`. For a discounted item it sends `itemDiscounts`, switches `unitPrice`, variant prices and subtotals to listed prices, and drops `offers[]`. The live docs describe this correctly. pos-integration-docs PR 27 (open) as pushed at `f61796f`, and `markdown-export/` before its 2026-12-26 correction, say "Not yet available" and "`unitPrice` is already the charged price".
- Impact: if PR 27 merged as pushed, a partner following it would bill the listed price on discounted items, so its total would be higher than what the customer paid.
- Do now: put the live item-discount wording back into PR 27 before it merges, confirm the production deploy includes the code, and tell live generic partners about the price change.
- Acceptance: the docs match a real discounted order payload. Then change the GT-D4 tag to `DOCS_ALIGNED` and drop `[DOC TRAP]` from eval Q29 and Q50.

## E2 (P2) `finalPrepTime`, `prepTimeDetails`, `reasonDetails` are documented as planned but not implemented
- Evidence: not read on order-status inbound; `prepTimeDetails` not on the unified outbound order for generic partners.
- Impact: silently dropped if sent.
- Decide: implement or keep "not yet available" (docs already say the latter).
- When shipped, update: docs, GT-D4, GT-E2, eval Q29 and Q36.

## E3 (P1) `payment.amountPaid` is always 0 on the unified contract
- Evidence: `TransformOrder` sets `AmountPaid: 0`. Docs now warn partners. Order validator in `internal/validation/order/order.go` still has no callers.
- Impact: partners that reconcile on `amountPaid` see 0.
- Acceptance: `amountPaid` equals the billed total for online-paid orders.
- When shipped, update: docs Payment row, GT-D2, eval Q27, playbook P8.

## E4 (P2) `otp.drop` is generated in OMS but never delivered to the POS
- Evidence: OMS builds pickup and drop OTPs; PG `orders.OTP` has only `pickup`. Drop OTP for captains is a separate OMS/config-manager concern (`oms-feature-gate/DROP_OTP` in ownly-documentation).
- Impact: partners cannot verify drop-off with a POS-side OTP.
- Acceptance: `otp.drop` reaches eligible partners when product wants that.
- When shipped, update: docs OTP table, GT-D3, eval Q28.

## E5 (P3) `customer.lastName` and `deliveryMode` semantics
- Evidence: generic partners get full name in `firstName`. `deliveryMode` is `self_delivery` for DOTPE on PG `release` only (`master` sends `delivery`), while the self-delivery POSes are `JFL`, `EATCLUB`.
- Decide: split the name, or leave. Make `deliveryMode` consistent with `SelfDeliveryPoses` if intended.
- When changed, update: docs, GT-D5, GT-D6, eval Q30.

## E6 (P3) `FormatNextAvailableAtMessage` returns an empty message for millisecond input
- Evidence: RS `FormatNextAvailableAtMessage` still uses `time.Unix(nextAvailableAt, 0)` while callers/docs treat the value as millis. Store/item **scheduling** uses millis correctly (GT-C1); only the user-facing message is wrong.
- Acceptance: use `time.UnixMilli`, align tests, run the suite.

## E7 (P1 for onboarding speed) PG `release` and `master` have diverged; production ref still unconfirmed
- Evidence (2026-12-25): configadmin, the Kong consumer client and the unified client are now on both branches, so the earlier "release lacks them" point is closed. The branches still differ: async client list (nine more partners on `release`), DOTPE `deliveryMode` (E5), and the archived-outlet fix #531 (`master` only).
- Impact: the bot cannot say which behaviour applies, and a deploy from the other branch would change partner behaviour. The nine extra partners have no static adapter on `master`, so a deploy from `master` would leave each of them dependent on a valid config-manager record.
- Decide: confirm the production ref and that the config path is live (Ops 0), then bring the branches back together.
- Also: the PG card is still marked Unmerged although its branch is now in `master`; re-run the catalog from the deploy ref.

## E8 (P2) Order-status inputs are not validated
- Evidence: OMS `resolveNonAcceptStatusUpdate` writes unknown statuses onto the order. `reason` has no enum check. PG now rejects an empty `orderId` or `status` (2026-12-25) but still does not check the status value.
- Impact: typos corrupt order status silently.
- Acceptance: reject unknown statuses with 400; validate `reason` once docs and code agree.
- When shipped, update: docs, GT-E2, GT-E4, eval Q37 and Q38.

## E9 (P3) Dead code: order validator
- Evidence: `ValidateOrder` in PG has no callers on master.
- Decide: wire it in (after E3) or delete it.

## E10 (P1) Partners may receive the same order twice
- Evidence: OMS `PostWithRetry` retries immediately on network errors, timeouts and 5xx when enabled. Catalog: placement failure → `ORDER_FAILED`; retries can still hit the partner more than once before that. Docs tell partners to be idempotent.
- Acceptance: deliberate retry policy (backoff, limit) and a stable idempotency story. Confirm configured retry count in ops-facts section 4.

## E11 (P2) Menu-processing callback is not retried
- Evidence: one attempt; failure logged as `error_sending_menu_processing_status`.
- Acceptance: retry with limits, or a partner-visible status fetch. Docs tell partners to push again.

## E12 (P2) Inventory auth header contradicts the rest of the contract
- Evidence: docs still show `Authorization` / Basic for `item-status`; PG treats all calls the same via Kong `x-consumer-username`. Kong config is not in these repos.
- Action: confirm in Kong and make the docs one story. Update GT-A1, Ops 2, eval Q1 and Q2. **This is the main remaining `[DOC TRAP]` after the 30-11-2026 docs fix.**

## E13 (P2) Rider phone is not masked on the POS rider-status payload
- Evidence: OMS sends the stored phone. Captain phone masking for the customer app is a separate IC/OMS toggle (`CAPTAIN_PHONE_MASKING`).
- Decide: mask the POS payload, or keep the docs' "not guaranteed" wording (already present).

## E14 (P2) Store/item re-enable scheduling can fail silently
- Evidence: ownly-documentation RS open risk — `PushInventory` / `UpdateRestaurantStatus` schedule re-enable in a goroutine and can discard scheduling errors. Partners who send correct millis can still see a store stay closed.
- Acceptance: surface scheduling failure to the caller or retry; update GT-C2 / P1 when fixed.

## E15 (P2) Customer-cancel may re-notify the POS on retries
- Evidence: OMS catalog open risk — customer cancel lacks a firm status/lock guard and can re-notify POS and dispatch. Partners must treat cancel as idempotent (GT-F3).
- Acceptance: status gate + idempotent notify. Update GT-F3 when fixed.

## E16 (P3) Docs and catalog hygiene
- `export_docs.py` hardcodes a machine path; derive `ROOT` from the script location and keep `markdown-export/` current for the bot.
- Prefer field tables over historical changelog bullets when they disagree (GT-G3).
- Promote POS-relevant taxonomy terms from `ownly-documentation/tech/taxonomy/proposed/pos-gateway.md` (and related proposed files) into the canonical `tech/taxonomy/` when owners are ready: POS, POS client id, Unified POS, Store id on POS, Unified menu, Menu push log, Self-delivery POS, Captain status steps, Trade zone, Ordering enabled, Brand order search, Call masking, Config request.

## E17 (P2) Catalog open risks that can confuse L1 triage (do not tell partners the exploit path)
- Evidence: PG card open risks — RS JSON error bodies treated as menu/store-status success; async menu auto-commit with no DLQ; order relay has no bookingOrderId dedupe; call masking / order-status lack ownership checks; POS config routes have no in-service auth.
- Impact: partners can see SUCCESS / 200 while Ownly never applied a change; duplicates and missed async menus. Ops already covered for retries (E10) and callbacks (E11).
- Action: close or mitigate in PG; until then keep GT-B9 / P4 / P8 triage wording and never surface the open-risk list to partners (GT-G4).

## E18 (P2) Decide how takeaway orders reach POS partners before the takeaway pilot widens
- Evidence: `ownly-documentation/tech/plans/ownly-takeaway/` F14 (release Debt, placeholder, atom A27): which POS partners qualify and how the order type reaches them is open. Takeaway code is now on OMS `release` behind `oms-feature-gate/TAKEAWAY` (2026-12-25), limited to outlets on Ownly's own POS; pos-gateway gets no takeaway signal. The unified contract has no takeaway order type; UrbanPiper and KFC transformers already map `takeaway` to pickup.
- Impact: POS-run outlets cannot be eligible for takeaway, and if a takeaway order ever reached a POS it would look like a delivery order with no rider status.
- Decide: the field and values on the unified order relay, which partners must support Mark Ready (`FOOD_READY`), and the docs change. Point the takeaway inventory at the PG card (still says "No card" on 2026-12-18). F15's takeaway-only food-ready ownership check leaves POS `FOOD_READY` relays alone; keep it that way or make PG send the restaurant id first.
- When shipped, update: partner docs, `ground-truth.md` GT-H1 and GT-D6, eval Q57, escalation policy section 1 rule 3.
