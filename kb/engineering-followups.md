# Engineering follow-ups found while building the L1 support knowledge base

Basis: `origin/release` (production) of `pos-gateway`, `order-management-service` and `restaurants-service`, read from local clones (not freshly fetched; a dry-run fetch showed newer commits on `origin/master` of `pos-gateway`). Verify each item on the current branch before filing.

Each item says what is wrong, the evidence, the customer impact, and a suggested acceptance criterion. Nothing here has been changed in the code. The partner docs in `index.html` were changed to match production (see the 30-11-2026 change-log entry), so docs and code are consistent for now; each item below says what to update when the code changes.

Priority: P1 causes partner-visible failures or silent data loss; P2 causes confusion or workarounds; P3 cleanup.

---

## E1 (P2) Item-level discounts exist only on unmerged branches
- Evidence: `pos-gateway` branches `origin/refactor/item-lvl-discount` and `origin/refactor/item-lvl-discount-staging` (commit `6c760f0`, 2026-10-19) add `ItemDiscounts` and `applyItemDiscount`. Release and master have no `ItemDiscounts` field on the order item.
- Impact: partners were told (docs of 2026-10-16) to expect `itemDiscounts`, `discountAmount` and listed prices in `unitPrice`. Production sends per-item `offers[]` and charged prices instead.
- Decide: merge and release, or drop. Acceptance: the order relay payload matches the docs for a discounted item, with a test that covers item and variant discounts.
- When shipped, update: docs (remove "Not yet available" from Item, Item discount, Variants), `ground-truth.md` GT-D4, eval Q29 and Q50.

## E2 (P2) `finalPrepTime`, `prepTimeDetails`, `reasonDetails` are documented but not implemented
- Evidence: no reference in any branch of `order-management-service` or `restaurants-service`, and none of `finalPrepTime` or `reasonDetails` in `pos-gateway`. `prepTimeDetails` exists in `pos-gateway` only for the PETPOOJA and URBANPIPER transformers.
- Impact: partners may send `finalPrepTime` and `reasonDetails` and expect them to be used. They are silently dropped.
- Decide: implement (add to `OrderStatusUpdateRequest` and OMS) or keep as not yet available. Acceptance: field is accepted, stored and visible in OMS, with validation as documented, and the docs are changed back.
- When shipped, update: docs, GT-D4, GT-E2, eval Q29 and Q36.

## E3 (P1) `payment.amountPaid` is always 0
- Evidence: `TransformOrder` in `pos-gateway` `internal/posgateway/handler/transformer.go` sets `AmountPaid: 0` (release). The order validator in `internal/validation/order/order.go` that would check `amountPaid == total` has no callers.
- Impact: partners that reconcile or print the paid amount see 0.
- Acceptance: `amountPaid` equals the billed total for online-paid orders. Decide what it should be for any partial payment flow.
- When shipped, update: docs Payment row, GT-D2, eval Q27, playbook P8.

## E4 (P2) `otp.drop` is generated but never delivered
- Evidence: OMS `place_order_service.go` builds `order.OTP{Pickup, Drop, DropRequired}`; `pos-gateway` `orders.OTP` has only `pickup`.
- Impact: partners cannot verify drop-off with the OTP, although the docs list it.
- Acceptance: `otp.drop` and the drop-required flag reach the partner for eligible orders.
- When shipped, update: docs OTP table and sample, GT-D3, eval Q28.

## E5 (P3) `customer.lastName` and `deliveryMode` semantics
- Evidence: generic partners get `customer.firstName` set to the full name and no `lastName`; `deliveryMode` is `self_delivery` only for DOTPE (release).
- Impact: docs marked `lastName` as required and described `deliveryMode` for all partners.
- Decide: split the name, or leave. Make `deliveryMode` consistent with `SelfDeliveryPoses` (`JFL`, `EATCLUB`) if intended.
- When changed, update: docs Customer and Order info rows, GT-D5, GT-D6, eval Q30.

## E6 (P3) `FormatNextAvailableAtMessage` returns an empty message for millisecond input
- Evidence: `restaurants-service` `internal/types/common/unified.go` converts with `time.Unix(nextAvailableAt, 0)` although the value is in milliseconds, so the 48-hour guard returns `""`. Its unit test passes `UnixMilli()` values and expects "Available at 3PM today", while the function formats `3:04 PM`; the function and its test disagree. I did not run the tests.
- Impact: item metadata does not get the "Available at ..." message (`restaurants/service/helper.go`).
- Acceptance: use `time.UnixMilli`, align the format with the test, and run the test suite.

## E7 (P1 for onboarding speed) Config-driven unified POS client is on master only
- Evidence: on `release`, `pos-gateway` has no `internal/configadmin`, `internal/serviceclients/kong` or `internal/posclients/unified`. On production each partner needs a client, constants, a helm config block and a deploy; async menu is a hard-coded list (`ClientIDsEnabledForAsyncMenuProcessing`).
- Impact: new-partner onboarding on production is slow and needs engineering. The L1 bot has to send credential and onboarding questions to humans.
- Decide: release date for the master-only flow. When released, update `ground-truth.md` GT-A2 and GT-A3 (remove `MASTER_ONLY`), `ops-facts.md` section 3, and eval Q3 and Q4.

## E8 (P2) Order-status inputs are not validated
- Evidence: OMS `resolveNonAcceptStatusUpdate` (`restaurant_status_service.go`) writes any unknown status onto the order. `reason` has no enum check. The gateway checks only that `orderId` is present.
- Impact: a typo or a wrong status such as `CUSTOMER_CANCELLED` sent from the partner corrupts the order status silently.
- Acceptance: reject unknown statuses with 400, and validate `reason` against the documented enum once the docs and code agree.
- When shipped, update: docs "Rules to follow" callout, GT-E2, GT-E4, eval Q37 and Q38.

## E9 (P3) Dead code: order validator
- Evidence: `ValidateOrder` in `pos-gateway` `internal/validation/order/order.go` has no callers on release.
- Decide: wire it in (after E3) or delete it. Do not rely on it as a safeguard.

## E10 (P1) Partners may receive the same order twice
- Evidence: OMS `PostWithRetry` (`internal/utils/http_client.go`) retries immediately, with no delay, on network errors, timeouts and 5xx when retries are enabled (`POSGatewayService.Retry`). `pos-gateway` returns 500 when the partner call fails, so the partner can be called again for the same order.
- Impact: duplicate orders at slow or flaky partner endpoints. The docs now tell partners to be idempotent on `orderId`.
- Acceptance: a deliberate retry policy for order delivery (backoff, limit), and a stable idempotency key sent to partners. Confirm the configured retry count (see `ops-facts.md` section 4).

## E11 (P2) Menu-processing callback is not retried
- Evidence: `handlerCallbackProcessing` in `pos-gateway` `handler/helper.go` sends one attempt and returns a status error (`error_sending_menu_processing_status`) that is logged to the push-menu log.
- Impact: a transient partner outage loses the result of an async menu push.
- Acceptance: retry with limits, or a way for partners to fetch the status. The docs now tell partners to push again.

## E12 (P2) Inventory auth header contradicts the rest of the contract
- Evidence: the docs describe `Authorization` for `item-status` and `key` elsewhere; the gateway code treats all calls the same (Kong supplies `x-consumer-username`). The Kong route and plugin config is not in any of the three repos.
- Action: confirm in Kong what `item-status` accepts and fix the docs to one story. Update GT-A1, Ops 2 and eval Q1 and Q2.

## E13 (P2) Rider phone is not masked
- Evidence: OMS `getRiderPhone` returns the stored phone. The docs sample showed a masked phone.
- Decide: mask it, or state clearly that it is not masked. The docs now say it is not guaranteed to be masked.

## E14 (P3) Docs source hygiene
- `export_docs.py` hardcodes `/Users/tvrj/pos-integration-docs`. Make `ROOT` derive from the script location and commit the script and `markdown-export/` (or generate them in CI) so the bot's source stays current.
- The docs repo `index.html` is one very large line-based file; consider a build step that generates it from structured source so contract changes cannot drift from the code.
