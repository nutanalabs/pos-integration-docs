# Ownly POS integration: ground truth

Purpose: what production does for POS partners, so the L1 support bot never repeats a documentation or folklore error.
Where this file and `index.html` / `markdown-export/` disagree, **this file wins**.

## How to read this file

- **Basis (code)**: `pos-gateway` (PG, `origin/release` @ `19a0d15` and `origin/master` @ `92bb053`), `order-management-service` (OMS, `origin/release` @ `a1278503`) and `restaurants-service` (RS, `origin/release` @ `215efbf2`), fetched and spot-checked 2026-12-25 for the entries marked "2026-12-25" below. Other entries were last checked 2026-12-04 (PG `4d672f2`, OMS `23dfd5b3`, RS `c1c6f668`). PG `release` and `master` have diverged: each has commits the other lacks, so neither is simply "ahead". Which ref production runs is still unconfirmed (Ops 0).
- **Basis (cross-service)**: `ownly-documentation` `origin/master` @ `b0a9965` (2026-12-25; earlier basis `7c2cf2f`, 2026-12-18). The service and toggle indexes were rebuilt on 2026-12-23. POS-relevant cards: **PG** `docs/service-catalog-2` @ `4fe92e95` (2026-12-18; card still marked **Unmerged**, but that branch is now in PG `master`, not in `release`), restaurant-app-api `docs/service-catalog-2` @ `62eb76e7` (2026-12-19), RS `53437205` and profiles-dashboard `c284de0f` (both 2026-12-18, unchanged), OMS / IC (2026-12-04, unchanged), plus feature-toggles, `tech/flows/` and the Ownly Takeaway plans (GT-H1). Code still wins over an Unmerged catalog card when they disagree.
- **OMS** = `order-management-service`. **RS** = `restaurants-service`. **PG** = `pos-gateway`. **IC** = `identity-cloak`.
- **Basis (docs)**: the 30-11-2026 corrections are in pos-integration-docs PR 27 (`docs/index-html-updates`), still open on 2026-12-26. docs.ownly.food serves `master`, last changed 2026-11-12, without them. Where an entry says the docs "now" say something, read it as PR 27 and `markdown-export/`, not the live site, until that PR merges. Partners may be reading the older text.
- File paths are repo-relative without line numbers; search for the named symbol.



### Tags


| Tag                 | Meaning                                                                 | What the bot does                                                                                              |
| ------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `DOC_BUG`           | Docs still state something the code contradicts.                        | Answer with the code behavior. Never quote the docs value.                                                     |
| `DOC_AHEAD_OF_CODE` | Docs describe a planned field that is not populated or read in code.    | Say it is not available yet. Do not tell partners to send or expect it. Escalate if the partner depends on it. |
| `DOCS_ALIGNED`      | Docs (as of 30-11-2026) match production; kept here as the verified fact. | Answer from this entry or the docs; prefer this entry if anything drifts again.                                |
| `OMITTED`           | Real behavior the partner docs do not spell out.                        | Use it for triage and explain it.                                                                              |
| `CONFIG_DRIVEN`     | Depends on Consul/helm/Vault/config-manager values not in the repos.    | Do not state a number or per-partner list. Escalate or use `ops-facts.md`.                                     |
| `MASTER_ONLY`       | Present on only one PG branch (`master`), so it may not be what production deploys. | Do not describe as live until Ops confirms the deploy branch.                                             |
| `CATALOG`           | Confirmed in `ownly-documentation` service cards / feature-toggle map.  | Safe architectural fact; still escalate for per-partner enablement values.                                     |
| `PLANNED`           | An Ownly initiative in `ownly-documentation/tech/plans/` that is not live and not on the partner contract. | Say it is not available today. Never give dates, eligibility or field names. Escalate as a roadmap question. |


---



## System map (from Ownly documentation)



### GT-S1 `CATALOG` Who owns what in a POS order

- **OMS** owns the order lifecycle: place with the restaurant through PG, schedule acceptance expiry / soft expiry / IVR / breach checks, book delivery, push rider status and customer cancel to the POS, refunds. Brand order search is also served by OMS (orders-read-api); PG only bridges eligible POS clients to it.
- **PG** is the POS edge: inbound partner APIs (menu, inventory, store status, timings, serviceability, restaurant onboarding, order status, food-ready, call masking, brand order search) and outbound relays to the partner (order create, rider status, customer cancel). It does **not** own order state or the live menu/restaurant SoR — it forwards. Catalog: Kong authenticates partners; PG does not. Known catalog callers of PG: OMS, profiles-dashboard, restaurant-app-api.
- **RS** is system of record for restaurants, unified menus, inventory and store status; POS menu/inventory/status/timings/onboarding land here after PG. PG keeps only raw POS payloads (`pos_menu`, `pos_rx`) and menu push audit (`menu_logs`).
- **IC (`identity-cloak`)** owns call masking (Galaxy static IVR + Airtel dynamic for Ownly). OMS links/delinks at placement and terminal status; PG's `GET /api/v1/contact` is the partner-facing bridge into that system.
- **dispatch-service** receives self-delivery rider location pings that PG forwards for self-delivery POS (JFL, EATCLUB).
- **config-manager** holds unified POS connection configs (`pos-providers-config`) and the config-request workflow PG/configadmin uses; empty `configManager.host` disables lookups (static adapters only).
- **restaurant-app-api** is the Ownly partner (RMS) app BFF; it forwards some menu/inventory/contact calls to PG/RS with `x-consumer-username` set to the outlet's POS name. It is not the external POS partner API. Journey note: non-Ownly POS restaurants are told to act in their POS ("Visit POS to take action"); Ownly-POS outlets get in-app accept/menu edit.
- **profiles-dashboard** is the internal ops UI that can request/approve/reject POS integration and soft-expiry config changes (maker-checker), and can load POS test restaurant / POS logs via PG. Partners never use it.



### GT-S2 `CATALOG` Domain language partners will hear internally

- **POS** / **POS client id** = restaurant point-of-sale or aggregator integrated through PG (Petpooja, UrbanPiper, LimeTray, JFL, KFC, Pizza Hut, unified POS, …). The Kong consumer name is sent as `x-consumer-username` (outbound relays may use `pos-provider`).
- **Unified POS** = a POS on Ownly's own integration contract, configured only by a config-manager record (`pos-providers-config`), not a hard-coded static adapter.
- **Store id on POS** = the partner's store id, mapped to an Ownly restaurant as `restaurants.restaurantIdOnPos` (also called providerId / outletId / menusharingcode depending on vendor).
- **Captain** = delivery partner; partner docs say **rider**. Same person. **Captain status steps** (self-delivery): accepted, arrived, started, reached, delivered → OMS captain API.
- **Soft / hard expiry** = first and final restaurant-acceptance timeouts on OMS.
- **Unified menu** = the canonical menu shape every POS menu is transformed into before RS receives it.
- **Menu push log** = PG `menu_logs` audit of one push outcome (internal ops / dashboard; do not assume partners can call `GET /api/v1/menu-logs`).
- **Ordering enabled** = store online/off flag (`orderingEnabled` / store status).
- **Trade zone** = time-windowed delivery area for a self-delivery store, pushed as H3 hexes (serviceability).
- **MENU_CORRECTION_REQUIRED** = onboarding / restaurant funnel status after a failed menu validation. Pre-live POS funnel statuses also include `TEST_ORDER_PENDING`, `TEST_ORDER_PLACED`, `MENU_PUSH_PENDING`, `MENU_PROCESSED`, `PRE_LIVE_CATALOGING`, `REVIEW` (restaurant-app onboarding journey).



---



## A. Authentication and onboarding



### GT-A1 `DOC_BUG` + `CATALOG` Inbound auth is Kong `key` → `x-consumer-username`

- Partners authenticate to Ownly with a `key` header. Kong key-auth validates it and injects `x-consumer-username`, which PG reads as the client ID (`getXConsumerUserName` in `internal/posgateway/handler/helper.go`). PG catalog: PG itself does **not** authenticate POS callers.
- There is **no Basic Auth code path** in PG. The docs still document `Authorization` (and show `Authorization: Basic …`) for `POST /api/v1/item-status` while every other call uses `key`. That split is not backed by PG code; whether Kong treats `item-status` differently is `CONFIG_DRIVEN` (Ops 2).
- Bot: tell partners to use the header each contract lists; if `key` is rejected on `item-status`, escalate.



### GT-A2 `OMITTED` Outbound auth (Ownly to the partner) is configured per provider

- Hard-coded providers live under `internal/posclients/<provider>/` with helm/config blocks.
- A **unified** client (`internal/posclients/unified`) reads connection details (base URL, headers, paths, timeouts, `asyncMenuProcessing`) from config-manager. Since the 2026-12-25 check it is on both PG `release` and `master`. Whether a given partner uses it depends on a live config record (`CONFIG_DRIVEN`, Ops 0).
- The partner's own auth scheme for calls from Ownly is whatever Ownly configured at onboarding. The bot must not promise a particular scheme.



### GT-A3 `CONFIG_DRIVEN` + `OMITTED` + `CATALOG` Partner onboarding: code vs config-manager

- Corrected 2026-12-25: `internal/configadmin` (create/list/approve/reject config requests via config-manager), the Kong consumer client and `internal/posclients/unified` are now on **both** PG `release` and `master`. An earlier version of this entry said `release` lacked them.
- A **valid** config-manager record for a POS wins over its static adapter; an invalid or missing record falls back to the static adapter (a config-only POS then fails with 500). Approving a create request mints a Kong key (consumer + key-auth + ACL groups `pos-provider` and POS name) and rolls the key back if Kong setup or approval fails (`CATALOG`).
- profiles-dashboard exposes the maker-checker UI for POS config and soft-expiry (`CATALOG`). A usable config record also decides sync or async (`asyncMenuProcessing`); without one, the hard-coded list `ClientIDsEnabledForAsyncMenuProcessing` applies (GT-B3). An empty `configManager.host` turns config-manager lookups off (static adapters only).
- Bot: do **not** tell partners a self-service portal is live. Credential, sandbox and go-live questions escalate. That the code is on both branches does not prove the config path is switched on in production: ask Ops (Ops 0).



### GT-A4 `OMITTED` + `CATALOG` Store mapping must exist before any push works

- Menu push: if the restaurant is not mapped for the POS, PG returns HTTP 400 `{"error":"Store not found"}`. RS returns 404 "Restaurant not found" when the PG lookup passes but RS cannot resolve it.
- Inventory and store-status push: PG returns 400 `{"error":"Restaurant Menu not found"}` (corrected 2026-12-25; this was attributed to RS).
- POS restaurants in the Ownly onboarding funnel wait at `MENU_PUSH_PENDING` until a valid menu is pushed (`CATALOG` / restaurant-app onboarding journey).
- Triage: almost always "Ownly has not mapped your store id" or "the store id does not match". Collect `restaurant.providerId` / `restId` and escalate to onboarding.



### GT-A5 `OMITTED` + `CATALOG` `POST /api/v1/restaurant-details` is create-only

- PG restaurant onboarding from a POS payload is create-only (`request_type` must be 1). It does not update an existing restaurant whose status is in the blocked list (`restaurantServiceConfig.blockedUpdateStatuses`; default includes `TEST_ORDER_PENDING`, `TEST_ORDER_PLACED`, `PRE_LIVE_CATALOGING`, `ACTIVE`, `INACTIVE`).
- If the only existing match for the store id is an **archived** restaurant, PG `master` ignores it and creates a new restaurant (`MASTER_ONLY`: fix #531 is not on `release` as of 2026-12-25). Do not promise either behaviour; escalate re-onboarding of an archived outlet.
- Bot: partners asking to "update outlet details via the POS API" escalate; mapping/status changes go through Ownly onboarding, not a general update API.



### GT-A6 `CATALOG` + `CONFIG_DRIVEN` A new restaurant outside a launched city can be held ON_HOLD

- When `onHold.enabled` is on, restaurant creation puts a restaurant whose location is outside every onboarded city in status `ON_HOLD` (reason `CITY_NOT_ONBOARDED`) instead of its normal creation status. An hourly job re-checks every ON_HOLD restaurant and releases it to its creation status once its city goes live. Off or missing: restaurants are created in their normal status anywhere.
- Now in RS code on both `release` and `master` (2026-12-25), and the hourly job is enabled in the production helm values. Creation itself still depends on Consul `rapido/restaurants-service/onHold/enabled`, whose live value is `CONFIG_DRIVEN` (Ops 0).
- Bot: if a partner onboarded an outlet that is not going live, do not say why from this entry alone and never mention internal routes or the re-evaluation job. Collect `restId` / store id and city and hand off to onboarding (escalation rule 3).



---



## B. Menu push (`POST /api/v1/menu`)



### GT-B1 `DOCS_ALIGNED` Success messages

- Sync partners: HTTP 200 `{"message":"Menu processed successfully"}`.
- Async partners: HTTP 200 `{"message":"Menu request is queued for processing"}` — queued only, not live.
- Docs (30-11-2026) match; do not invent other success strings.



### GT-B2 `DOCS_ALIGNED` Error bodies use `error`

- Typical failures return `{"error":"<text>"}` (400 "Client ID is required", 400 "Invalid request", 400 "Store not found", 400 "Callback URL is required for async processing", 500 "Failed to queue menu request").
- Sync validation failures return `{"error": <object>}` with a `data` payload listing failing fields. Each entry has `type`, `resourceId` and `reason`, and may also carry `itemId`, `categoryId`, `skuId` and `fieldName` (2026-12-25, both branches). The same entries appear in `data` on the async callback (GT-B4).



### GT-B3 `OMITTED` + `CATALOG` Sync vs async is per partner; `callbackUrl` only for async

- Async: `asyncMenuProcessing` on a usable config-manager POS record decides; without one, the hard-coded `ClientIDsEnabledForAsyncMenuProcessing` applies. **KFC and PIZZAHUT are no longer on that list on either branch** (2026-12-25), and `release` lists more partners than `master` (Ops 6). Do not tell a partner which mode they are in unless Ops confirms. Async work is published to Kafka `command.restaurant.push_menu` (keyed by POS store id).
- Async without `callbackUrl` → 400 "Callback URL is required for async processing".
- Sync partners get validation results in the HTTP response.
- Catalog: Consul `rapido/pos-gateway/toggles/enableConsumers` must be on for the push-menu consumer to run. If it is off/missing, async menus are accepted (queued) but never processed and no callback is sent (fails closed). That is `CONFIG_DRIVEN` for the live value — escalate if a partner reports repeated "queued but nothing happened".
- RS also gates which providers may push menus via `eligibleProvidersForDirectMenuPush.providers` (`CATALOG` / feature-toggles). Empty allowlist means none. That is `CONFIG_DRIVEN` for the live list.



### GT-B4 `OMITTED` Callback payload and request id

- Callback body: `{restId, requestId, success, errorMsgs?, data?}` (`MenuProcessingStatus`).
- `requestId` comes from an explicit request id when present, otherwise from the **last path segment of** `callbackUrl` (`extractIDFromURL`).
- A callback failure is logged (`error_sending_menu_processing_status`). No retry in the callback path; treat a missed callback as lost and ask the partner to re-push. Timeout is `CONFIG_DRIVEN`.



### GT-B5 `DOCS_ALIGNED` Validation rules

Checked in `internal/validation/menu/menu.go` and `internal/constants/constants.go`.

- Names: empty or longer than **100** rejected (`MaxNameLength`). Descriptions: longer than **2000** rejected. RS applies a second-stage name limit of **200**; partners hit the PG limit of 100 first.
- `foodType` is **case-sensitive**: `veg`, `non veg`, `egg`, `vegan`, `not Specified`.
- Charge `type`: `FIXED_PER_CART`, `FIXED_PER_QUANTITY`, `PERCENTAGE_PER_CART`, `PERCENTAGE_PER_QUANTITY`, `FIXED`, `PERCENTAGE`.
- A category cannot hold both items and subcategories, and cannot be empty of both.
- Prices cannot be nil or negative. Circular variant-group references rejected. Negative tax or charge values rejected.
- Add-on groups: max > 0, max ≥ min, group must contain at least min add-ons.
- Prices truncated to 2 decimals. `markupPrice` equal to `price` is nulled. Empty timing slots default to 00:00–23:59.
- Item `gstType` / `taxIds` checks (required `gstType`, allowed GST rates) apply only to menus from Ownly's own POS (`OWNLY`), not to third-party POS partners (2026-12-25). Do not quote them to partners.
- Fields docs may mark Required but PG does not enforce include `imageUrl`, `inStock` and `billComponents`.



### GT-B6 `DOCS_ALIGNED` `ignoreOn.tax` means tax-inclusive, not "no tax"

- In RS (`normalizeTaxInclusivePrices`), items with `ignoreOn.tax` are treated as tax-inclusive: price is divided by (1 + sum of tax rates), rounded up to the paisa, then the flag is cleared.
- RS also injects default taxes and assigns default tax ids to items that have none.



### GT-B7 `OMITTED` + `CATALOG` Validation failure can move the restaurant status

- Failed second-stage validation can move the restaurant to `MENU_CORRECTION_REQUIRED` (RS). That status is part of the unified onboarding funnel.



### GT-B8 `OMITTED` JSON field casing for add-on groups

- Go decoding is case-insensitive, so `addOnGroupIds` and `addonGroupIds` both work inbound. Unknown fields are silently ignored.



### GT-B9 `OMITTED` + `CATALOG` Menu push outcomes are audited in `menu_logs`

- Every menu push outcome writes a `menu_logs` row (or dumps a redacted payload to logs when restId/POS is missing). Internal ops can inspect via `GET /api/v1/menu-logs` and profiles-dashboard POS logs; partner exposure of that route is `CONFIG_DRIVEN` (Ops 7) — the bot must not tell partners to call it unless Ops confirms it is exposed to them.
- Catalog runbook: FAILURE rows carry displayMessage, errorSource and failurePoints; fix the cause and have the POS push again.



---



## C. Inventory and store status



### GT-C1 `DOCS_ALIGNED` + `CATALOG` Store-status `nextAvailableAt` is milliseconds

- RS compares `nextAvailableAt` with `time.Now().UnixMilli()` and schedules re-enable after `(nextAvailableAt - now) / 1000` seconds (`UpdateRestaurantStatus`).
- restaurant-app-api OpenAPI also documents epoch millis for inventory/store scheduling (`CATALOG`).
- A value in seconds (10 digits) is treated as a past time: no auto re-open; store stays closed until someone sends `orderingEnabled: true`.
- First triage for "store stayed closed": how many digits is `nextAvailableAt`? Correct values have 13 digits.



### GT-C2 `OMITTED` Store-status guards and scheduling risk

- Archived restaurants are blocked from status updates.
- Scheduled updates are ignored if the stored `nextAvailableAt` differs from the scheduled request (a newer manual change wins).
- Store-status success returns the plain message `success` for generic providers.
- **Catalog open risk (RS):** store/item re-enable is scheduled in a goroutine and scheduling errors can be discarded, so a correct millis value can still leave a store/item offline. If digits are correct and the time has passed, escalate.



### GT-C3 `DOCS_ALIGNED` Inventory response codes and messages

- Success: HTTP 200 `{"message":"All inventory updates processed successfully"}`.
- Partial success: HTTP **207** `{"message":"Partial success: X/Y updates succeeded"}`. Response does not list which failed; resend and escalate for logs if needed.
- `PETPOOJA` gets a different success body; that does not apply to other partners.
- Removed 2026-12-25: an "Inventory request is queued for processing" response was listed here, but PG code has no such message. Inventory is answered in the same HTTP call.



### GT-C4 `OMITTED` Inventory `nextAvailableAt` auto-restock is allowlisted

- Scheduled re-enable applies only to `InventorySchedulingEligiblePoses` in RS: `PETPOOJA`, `OWNLY`, `KFC`, `PIZZAHUT`, `DIGITORY`.
- For any other partner, `nextAvailableAt` on item-status is stored but does not schedule a restock. The partner must send `inStock: true`.



### GT-C5 `OMITTED` Bug: user-facing "Available at ..." message can be empty

- `FormatNextAvailableAtMessage` in RS documents epoch-millis input but calls `time.Unix(nextAvailableAt, 0)`. Millisecond values fail the 48-hour guard and return `""`. Affects internal/consumer-facing item metadata only, not GT-C1 scheduling. See `engineering-followups.md` E6.



---



## D. Order relay (Ownly → partner, `POST /api/v1/order/`)



### GT-D1 `DOCS_ALIGNED` Tax and charge `liabilityOn`

- Taxes carry `liabilityOn`. Restaurant-liable value is `"merchant"` (`TaxLiabilityRestaurant` in PG), not `"restaurant"`. Also: `vendor`, `aggregator`.
- Charges also use `liabilityOn` and are hard-coded to `"aggregator"`.



### GT-D2 `DOC_AHEAD_OF_CODE` `payment.amountPaid` is always 0 for the unified contract

- PG `TransformOrder` sets `AmountPaid: 0`. Docs now say this explicitly.
- Payment mode is `online`, or `OWNLY` for DOTPE. The order-level validator that would enforce `amountPaid == total` is never called (dead code).
- Bot: partners must use `orderInfo.total`, not `amountPaid`.



### GT-D3 `DOC_AHEAD_OF_CODE` `otp.drop` never reaches the partner

- OMS builds pickup and drop OTPs (`place_order_service.go`). PG `orders.OTP` has only `pickup`. Drop is dropped in transformation.
- Pickup OTP only for POSes/restaurants on an OMS allowlist after a geo check (`CONFIG_DRIVEN`). Drop OTP for captains is gated separately in OMS by config-manager toggle `oms-feature-gate/DROP_OTP` (`CATALOG`) — that is the customer/captain path, not the POS payload.



### GT-D4 `DOC_BUG` Item discounts are sent; the live docs are right, PR 27 is not merged

Changed 2026-12-25. This reverses the earlier version of this entry.

- PG code on both `release` (since 2026-12-10, fixed 2026-12-11) and `master` now puts item-level discounts on the generic partner contract (`TransformUnifiedIdsIntoPosOrderProviderIds` → `applyItemDiscount`).
- **When an item has `itemDiscounts`:** `unitPrice` on the item and its discounted variants is the **listed** price, before the discount. The item `subTotal` and `orderInfo.subTotal` are also before item discounts. Amount charged for the line = item `subTotal` − `itemDiscounts[].amount`.
- **When an item has no `itemDiscounts`:** its prices are the charged prices, as before.
- `itemDiscounts[]` fields: `id`, `title`, `mode`, `value`, `amount`, `itemAmount`, `variantAmount`, optional `couponCode`. `amount` = `itemAmount` + `variantAmount`, for the whole line with quantity included. `mode` and `value` are informational: use `amount`. A discounted variant also carries `discountAmount` for the whole line. Add-ons are not discounted.
- The raw `offers[]` array is **no longer sent** on the generic contract. An earlier version of this entry told partners to read it.
- An offer without a usable listed price produces no `itemDiscounts`, and the charged prices are left as they are.
- Petpooja, UrbanPiper, LimeTray, JFL, KFC and Pizza Hut have their own payload shapes; this entry does not describe them.
- Corrected 2026-12-26: docs.ownly.food already describes `itemDiscounts` and `discountAmount` correctly, with the same arithmetic as the code. The "Not yet available" wording was only in the unmerged PR 27 and in `markdown-export/`. See follow-up E1. The live docs do still describe `prepTimeDetails` as if it were sent.
- Not verified: that the production deploy includes this code. So answer conditionally ("if the item has `itemDiscounts`, then…"), which is right either way.
- `prepTimeDetails` is still `DOC_AHEAD_OF_CODE`: not on the generic order. Order-level `discounts[]` (`scope`, `value`, `type`) still carries brand-sponsored cart discounts.
- Bot: a partner whose totals went up after discounts appeared is probably treating the listed `unitPrice` as the charged price. Give the formula above. Escalate with `orderId` if the numbers still do not add up.



### GT-D5 `OMITTED` `customer.lastName`

- Docs no longer treat lastName as always required. For generic partners PG sets `customer.firstName` to the full name; `lastName` is populated mainly in JFL/KFC transformers.



### GT-D6 `OMITTED` `deliveryMode`

- The generic path sends `delivery`. The one exception, DOTPE as `self_delivery`, is on PG `release` only; `master` sends `delivery` to everyone (2026-12-25). Self-delivery POSes (`JFL`, `EATCLUB`) are not signalled through this field.
- Self-delivery POSes can also get `orderInfo.deliveryCharge` (`total`, `value`, `tax`) when the brand or restaurant owns the delivery fee. It is then included in `orderInfo.total`. They also get the full delivery address. Other partners get neither.



### GT-D7 `OMITTED` + `CATALOG` Customer phone is blank unless masking applies

- OMS replaces the customer phone with a masked number only for POSes in `IdentityCloakService.PosesEligibleForCxStaticCallMasking`. Other non-self-delivery POSes get an empty phone; OTP-masking POSes (`PosesEligibleForCxOtpCallMasking` / PG `identityCloakServiceConfig.posesEligibleForCxOtpCallMasking`) should call `GET /api/v1/contact`.
- Self-delivery POSes (`JFL`, `EATCLUB`) skip masking and receive the real number. They also push rider location / trade zones through PG → dispatch-service / RS, and send captain status steps into OMS.
- IC owns the masking numbers; OMS link failure → unmasked or empty phone is used (`CATALOG` dependency on_failure).
- Which POS is on which list is `CONFIG_DRIVEN`.



### GT-D8 `OMITTED` `orderId` sent to the partner is the display order number

- `BookingOrderId` is `GetDisplayOrderId` in OMS. OMS accepts Mongo id or order number back. Partners must echo the same `orderId` they received.



### GT-D9 `OMITTED` + `CATALOG` Partner must answer order relay with 2xx; failures and retries

- If the POS call fails or times out, PG returns 500 to OMS. Catalog: placement failure moves the order `PAYMENT_CONFIRMED` → `ORDER_FAILED` and triggers an order-failed WhatsApp.
- OMS→PG uses `PostWithRetry`: when enabled, retries immediately (no delay) on network errors, timeouts and 5xx. Partners must be idempotent on `orderId`. Retry count is `CONFIG_DRIVEN` (`posGatewayService.retry`).



### GT-D10 `OMITTED` + `CATALOG` When the partner does not accept

- On successful relay OMS schedules acceptance-expiry (hard), optional soft-expiry (ticket / wait then hard expire via RS soft-expiry config + OMS flag `orderTerminateCheck.rxSoftExpiry.isRxSoftExpiryFlowEnabled`), reminders, IVR and breach checks. All durations are `CONFIG_DRIVEN`. Do not state a number.



---



## E. Order status exchange (`POST /api/v1/order-status`)



### GT-E1 `DOCS_ALIGNED` Request key names

- Inbound struct reads `orderId`, `status`, `restaurantId`, `restaurantDetails`, `reason`, `metadata`.
- `restId` is silently dropped. Use `restaurantId`.
- Auto-accept flag: `metadata.isAutoAccepted` (boolean).
- Hard check in the handler: non-empty `orderId` **and** `status`. Otherwise 400 "Missing required fields: orderId, status" (2026-12-25; earlier only `orderId` was checked).
- Self-delivery POSes (`JFL`, `EATCLUB`) also send rider statuses here (`RIDER_ASSIGNED`, `RIDER_AT_STORE`, `OUT_FOR_DELIVERY`, `REACHED_DROP_LOCATION`, `DELIVERED`). `RIDER_ASSIGNED` needs `riderDetails.name` and `riderDetails.phone`, else 400 "riderDetails must include name and phone when status is RIDER_ASSIGNED". Other partners must not send rider statuses.



### GT-E2 `DOC_AHEAD_OF_CODE` `reasonDetails`, `finalPrepTime`, `ioos`

- None is read in current code. `reason` is free text with **no enum validation**, even though older changelog entries mention enums / `ioos`.
- Docs now mark `reasonDetails` and `finalPrepTime` as not yet available.



### GT-E3 `OMITTED` + `CATALOG` Routing and idempotency

- `FOOD_READY` → OMS `/orders/:id/food-ready`; other statuses → `/restaurant-status`.
- Repeated `RESTAURANT_ACCEPTED` is idempotent (OMS returns existing status).
- Terminal orders reject updates with HTTP 400 `order_invalid_state`.



### GT-E4 `OMITTED` Unknown status strings are accepted and written onto the order

- `resolveNonAcceptStatusUpdate` special-cases only a few values. Other non-empty strings (typos, `CUSTOMER_CANCELLED` from the partner) are written as the order status with an empty event type. Still true on OMS `release` 2026-12-25. An empty status is now rejected (GT-E1).



### GT-E5 `OMITTED` + `CATALOG` `RESTAURANT_CANCELLED` after acceptance is conditional

Allowed only when (`restaurant_cancel_post_accept_service.go` / toggle `rxCancellationPostAcceptance`):

1. `flowEnabled` is on.
2. Partner POS is in `enabledPoses` (or list contains `ALL`).
3. No `FOOD_READY` event exists.
4. Order status is `RESTAURANT_ACCEPTED`, `RIDER_ASSIGNED` or `RIDER_AT_STORE`.

Self-delivery orders (`JFL`, `EATCLUB`) skip conditions 3 and 4 (OMS `release`, 2026-12-25); 1 and 2 still apply.

Otherwise HTTP 400 `order_invalid_state`. Catalog: when allowed, cancel becomes an **ABORTED** order with refund. Items 1–2 are `CONFIG_DRIVEN`.



### GT-E6 `OMITTED` + `CATALOG` Test orders are auto-aborted on acceptance

- When a restaurant accepts a test order, OMS aborts it (`TEST_ORDER_ABORTED`), notifies the partner (customer-cancel path), and skips normal dispatch. Required for POS restaurants before `ACTIVE` in the onboarding funnel.



### GT-E7 `DOCS_ALIGNED` Response message

- Success: "Order status updated successfully". Customer-cancel endpoint: "Customer cancel status updated successfully".



---



## F. Rider status, customer cancel, call masking



### GT-F1 `DOCS_ALIGNED` Rider status enum

- Use underscores: `OUT_FOR_DELIVERY`. (Docs samples match.)



### GT-F2 `OMITTED` When rider status is not sent

- OMS does not send rider status for provider `OWNLY` or for self-delivery orders (`IsSelfDeliveryOrder`: `JFL`, `EATCLUB`).
- `EXPIRED` and `ABORTED` can be mapped to `CUSTOMER_CANCELLED` on the rider-status call.
- Rider phone: no masking guarantee in the POS payload; whatever OMS has stored is sent. IC may mask the captain phone the **customer** sees (`oms-feature-gate/CAPTAIN_PHONE_MASKING`); that is separate from the POS rider-status body.



### GT-F3 `OMITTED` + `CATALOG` Customer cancellation call

- OMS calls the partner's customer-cancel endpoint with `CUSTOMER_CANCELLED` (and abort reasons such as "Order aborted").
- Catalog open risk: customer cancel has weak status guards and can re-notify POS on retries. Partners must treat cancel notifications as idempotent on `orderId`.



### GT-F4 `OMITTED` + `CATALOG` Call masking `GET /api/v1/contact`

- Only `from=restaurant` and `to=customer` are valid. `orderId`, `from` and `to` required (400 otherwise).
- Caller's client id must be in `PosesEligibleForCxOtpCallMasking`, else HTTP **403** "Access denied." (`CONFIG_DRIVEN`). Empty allowlist ⇒ every POS gets 403 (fails closed).
- IC failure or empty number/OTP → HTTP 500 "Failed to fetch contact details".
- restaurant-app-api "Call Customer" for in-app POS names is a separate bridge into PG (`supportedPosNames` toggle); external POS partners use this public contact API.



### GT-F5 `OMITTED` + `CATALOG` Brand order search `POST /api/v1/orders`

- Eligible POS clients can list their brand's delivered orders. PG maps the Kong client to a brand via `orderManagementConfig.brandIdByClientId` and searches through OMS; unmapped clients get **403** (and a Slack alert). Statuses and lookback (`brandOrdersConfig.statuses`, `brandOrdersConfig.historyDays`, max 31 IST days) are server-side — callers cannot widen them.
- Which clients are mapped and the live status/history windows are `CONFIG_DRIVEN`. Bot: do not promise brand search to a partner unless Ops 6 confirms; escalate enablement requests.



---



## G. Cross-cutting



### GT-G1 `CONFIG_DRIVEN` Not answerable from the repos

Do not state values for: base URLs / environments, timeouts, retry counts, acceptance and soft/hard expiry windows, breach thresholds, IVR timing, IP allowlists, Kong route/plugin config, per-partner masking / post-accept / brand-search / call-masking allowlists, `enableConsumers`, rate limits (none in PG code; any limit would be at Kong), whether production PG is `release` or `master`.



### GT-G2 `OMITTED` Time zone

- Scheduling and user-facing time messages in RS use IST (`Asia/Kolkata`). Brand order search history is also counted in IST days. Timestamps on the wire are epoch values; see GT-C1 for units.



### GT-G3 `DOC_BUG` Remaining docs contradictions

- Inventory still documents `Authorization` / Basic while other contracts use `key` (GT-A1).
- Older changelog entries still list `ioos`, `prepTimeDetails`, etc. as shipped; the body of the docs now marks the unimplemented fields correctly. Prefer the field tables over the historical changelog.



### GT-G4 `CATALOG` What the bot must not leak from the PG service card

- The PG card lists open risks and some routes with no in-service auth (including `/api/v1/pos-config/*` and `GET /api/v1/menu-logs`). The 2026-12-18 card adds internal JFL-only promo and serviceability-callback routes to that set. Those are internal engineering concerns. Never describe unauthenticated internal routes, decrypted credential behaviour, or catalog open risks to partners. Escalate security reports without explaining exploit paths.



---



## H. Planned work that will touch POS partners



### GT-H1 `PLANNED` Takeaway (customer pickup) orders are not sent to POS partners

- Ownly Takeaway (the customer collects the order, no rider) is being built: plans in `ownly-documentation/tech/plans/ownly-takeaway/`, M1 is a Bangalore pilot. Changed 2026-12-25: the takeaway code is now merged to OMS `release` (@ `a1278503`), not only on feature branches. It is gated by config-manager `oms-feature-gate` / `feature=TAKEAWAY`, which limits it to Bangalore and named pilot customers and fails closed. Whether it is switched on in production is not known (Ops 0).
- **POS partners are not affected.** OMS `docs/features/takeaway-order.md` states that pos-gateway gets no takeaway signal, that only outlets on Ownly's own POS can be takeaway-enabled, and that OMS does not send those orders to pos-gateway.
- Sending takeaway orders to POS partners is feature **F14**, release **Debt**, a placeholder **not in M1**. Still open: which POS partners qualify and how the takeaway order type reaches the POS. The PRD says only POS partners that can mark food ready and show a takeaway order type will be eligible; outlets on other POS partners cannot enable takeaway.
- Planned design for POS partners, not live: for takeaway, `FOOD_READY` (Mark Ready) becomes a real step before handover; Delivered is set by the customer or auto-marked and reuses the existing "notify POS gateway" step; no rider status is sent; the masked customer phone goes to the POS exactly as for delivery.
- F15 (now on OMS `release`) adds an ownership check to OMS food-ready (403 `order_not_owned_by_restaurant`) for **takeaway orders only**, and an empty `restaurantId` is still accepted. Delivery Mark Ready, including a POS `FOOD_READY` relayed by PG (GT-E3), is unchanged.
- Code today: the unified generic contract has no takeaway order type (GT-D6). Some provider transformers (UrbanPiper, KFC) already map an order type of `takeaway` to the provider's pickup mode, but nothing upstream sends one.
- Bot: say POS integrations receive delivery orders only today and takeaway is not on the POS contract. Do not tell partners to build for it, name a field, or promise a date or eligibility. Hand off interest as a roadmap question (escalation rule 8).



---



## Where each entry's evidence lives (quick index)


| Entry              | Source        | Symbol or file to search                                                                               |
| ------------------ | ------------- | ------------------------------------------------------------------------------------------------------ |
| GT-S1, S2          | ownly-docs    | PG / OMS / RS / IC / restaurant-app-api / profiles-dashboard cards; `taxonomy/proposed/pos-gateway.md`; restaurant-app journeys |
| GT-A6              | RS + ownly-docs | `OnHoldConfig`, `RestaurantStatusOnHold`; RS card toggle `onHold.enabled`, runbook "Restaurants stay ON_HOLD" |
| GT-A1              | PG + catalog  | `getXConsumerUserName` (`handler/helper.go`); PG card "Does not authenticate POS callers"              |
| GT-A3, A5          | PG + catalog  | `internal/configadmin`, `internal/posclients/unified`, `resolveAdapter`, `IsRestaurantUpdateBlocked`   |
| GT-B1–B5, B9       | PG + catalog  | menu route, `validation/menu/menu.go`, `menu_logs`, `enableConsumers`, `command.restaurant.push_menu`  |
| GT-B6, B7, C1–C5   | RS            | `normalizeTaxInclusivePrices`, `UpdateRestaurantStatus`, `InventorySchedulingEligiblePoses`, `FormatNextAvailableAtMessage` |
| GT-D4              | PG            | `transformers/item_discount.go`, `TransformUnifiedIdsIntoPosOrderProviderIds` (`transformers/unified.go`) |
| GT-D1, D2, D5, D6  | PG            | `TransformOrder`, `types/orders/pos-unified-order.go`                                                  |
| GT-D3, D7–D10, E3–E6 | OMS + catalog | `place_order_service.go`, `restaurant_cancel_post_accept_service.go`, OMS/PG README Depends on / toggles |
| GT-E1, E2, E7      | PG            | `types/common/order-status.go`, order-status handler                                                   |
| GT-F1–F3           | OMS           | `rider_status_service.go`, `customer_cancellation_service.go`                                          |
| GT-F4, F5          | PG + IC + catalog | `validation/contact/contact.go`; `brand_orders_policy.go`; IC call-mask APIs; feature-toggles index |
| GT-G4              | ownly-docs    | PG card Guardrails / Open risks — do not ingest into partner answers                                   |
| GT-H1              | ownly-docs + OMS + PG | OMS `release` `docs/features/takeaway-order.md`, `takeaway-rollout.md`; `tech/plans/ownly-takeaway/` (`features.json` F14, `inventory.md` A27, `m1-01-f2-spike-status-mapping/decision.md`, F9 `run-report.md`); PG `transformFulfillmentMode` |
