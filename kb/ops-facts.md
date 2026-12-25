# Ops facts for the L1 support bot (to be filled in by a human)

Purpose: values the code and `ownly-documentation` catalog do not contain as live numbers, because they live in Consul, Vault, helm, Kong, config-manager or the network layer. The bot may quote only what is filled in here. Anything left as `TODO` means "the bot must escalate, not guess".

How to use:
- Fill each `Value`. Put the date and your name in `Confirmed by`. Re-confirm after any infra change.
- Do not paste secrets. Write where a secret is stored, not its value.
- `Where to look` points to the config key, helm path or Ownly catalog card. Service cards: `ownly-documentation/tech/service-inventory/services/<service>/README.md`. Feature toggles: `ownly-documentation/tech/feature-toggles/index.md`.
- Production deploy branch for `pos-gateway` must be confirmed (see section 0). `release` and `master` have diverged; behaviour on `master` only is tagged `MASTER_ONLY` in `ground-truth.md`.

Status legend: `TODO` (blank), `CONFIRMED`, `NOT_APPLICABLE`.

---

## 0. Deploy and catalog anchors

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Which git ref production `pos-gateway` runs (`origin/release` vs `master`) | TODO. As of 2026-12-25 both are active and diverged: `release` @ `19a0d15`, `master` @ `92bb053`. Both have configadmin, the unified client and item discounts. They differ on the async list, DOTPE `deliveryMode` and archived-outlet handling (GT-B3, GT-D6, GT-A5) | TODO | | Deploy / Argo. The PG card is not proof of the deploy ref |
| Whether config-manager unified POS client + configadmin maker-checker are live in production | Code is on both branches (2026-12-25). Live use needs `configManager.host` (Consul `rapido/config-manager-restaurant/svc/grpc-host`) set and a valid record per POS. Do not tell partners it is live until this is CONFIRMED | TODO | | GT-A3; profiles-dashboard POS config pages; PG card Feature toggles |
| Ownly catalog snapshot date last reviewed for this file | 2026-12-25 (`ownly-documentation` `origin/master` @ `b0a9965`, indexes rebuilt 2026-12-23; PG card 2026-12-18, restaurant-app-api 2026-12-19, RS and profiles-dashboard 2026-12-18, OMS/IC 2026-12-04) | CONFIRMED | kb revise 2026-12-25 | `ownly-documentation` service-inventory Snapshot rows |
| PG in-cluster host/port keys OMS uses | Consul `rapido/pos-gateway/svc/host` and `rapido/pos-gateway/svc/port` (not partner-facing) | CONFIRMED | kb 2026-12-04 | OMS helm `posGatewayService` |
| Async menu consumer enabled in production | Consul `rapido/pos-gateway/toggles/enableConsumers`. Off/missing ⇒ async menus queue but never process (GT-B3). Live on/off: TODO | Key CONFIRMED; value TODO | kb 2026-12-10 | PG card Feature toggles; feature-toggles index |
| Whether RS `onHold.enabled` is on in production (new restaurants outside a launched city created ON_HOLD; GT-A6) | Consul `rapido/restaurants-service/onHold/enabled`. Code is on RS `release` and `master`; the hourly re-check job is enabled in production helm values. Live value: TODO | Key CONFIRMED; value TODO | kb 2026-12-25 | Consul; RS card Feature toggles |
| Whether the takeaway pilot is on in production (GT-H1; does not reach POS partners) | config-manager `oms-feature-gate` / `feature=TAKEAWAY`; missing or invalid = off. Live value: TODO | Key CONFIRMED; value TODO | kb 2026-12-25 | OMS `docs/features/takeaway-rollout.md` |

## 1. Environments and hosts

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Sandbox / staging base URL for partners | TODO | TODO | | Kong route config; infra team |
| Production base URL for partners | TODO | TODO | | Kong route config; infra team |
| Is there a partner-facing sandbox with test restaurants? | TODO | TODO | | Onboarding runbook |
| Test restaurant and test order behaviour | On accept of a **test** order, OMS aborts it (`TEST_ORDER_ABORTED`), notifies the partner on the customer-cancel path, and skips normal dispatch (GT-E6). POS restaurants in the Ownly funnel typically need a successful test-order path before `ACTIVE`. Who issues the test restaurant / how partners request one: TODO | Mechanism CONFIRMED; process TODO | kb 2026-12-04 (OMS + onboarding taxonomy) | OMS `abortTestOrderAndSkipDispatchOnRestaurantAccept`; rx-onboarding / RS taxonomy |
| Public status page or incident channel partners can follow | TODO | TODO | | Support |
| The docs use `https://api.baseurl.com` as a placeholder. Real base URL to tell partners | TODO | TODO | | Kong |

## 2. Authentication and credentials

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Header the partner sends on `item-status`: `key` or `Authorization` (docs say `Authorization`; PG has no Basic Auth path, see GT-A1) | TODO — PG code only reads Kong-injected `x-consumer-username` from the `key` consumer path; confirm Kong plugin for this route | TODO | | Kong route and plugin config for `/api/v1/item-status` |
| Can the same key be used on all endpoints? | TODO | TODO | | Kong consumer / ACL setup |
| How a partner requests credentials and who issues them | Not partner self-service. Issued by Ownly. Internal maker-checker UI is profiles-dashboard → PG configadmin (Kong consumer + key on approve of a create request; only if section 0 says production is on that path). Bot always escalates. | Partial CONFIRMED | kb 2026-12-10 | Onboarding runbook; profiles-dashboard POS API; PG card Kong / configadmin |
| How long issuance takes | TODO | TODO | | Onboarding runbook |
| Key rotation: process, who to contact, whether old and new keys overlap | TODO | TODO | | Kong; security team |
| What Ownly sends to the partner for auth on outbound calls | **Per partner**, not one global scheme. Legacy: helm provider block. Unified (when a config record exists; section 0): config-manager POS object `headers` map. Never quote a specific header to a partner unless listed below for that partner. | Mechanism CONFIRMED | kb 2026-12-04 | PG helm / `internal/config/config.go`; unified config-manager types |
| Per-partner outbound auth (fill one row per live partner as needed) | TODO per partner | TODO | | Same |
| IP allowlisting: does Ownly call from fixed IPs, and does Ownly require partner IPs | TODO | TODO | | Infra / network team |
| TLS requirements for partner endpoints | TODO | TODO | | Infra |

## 3. Onboarding and go-live

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Steps to add a new partner on production | **Config path (code on both branches):** create a config request (profiles-dashboard / configadmin) with base URL, headers, paths, timeouts, `asyncMenuProcessing`; approve; Kong consumer is provisioned on approval. **Code path (partners needing their own payload shape):** client under `internal/posclients/<provider>/`, constants, helm block, deploy. Confirm section 0 before describing the config path as current. | Mechanism CONFIRMED; which path is live TODO | kb 2026-12-25 | PG `docs/add-new-unified-pos-instructions.md`; GT-A3 |
| Typical lead time from "partner ready" to "live on production" | TODO | TODO | | Engineering |
| How a partner's store ids get mapped to Ownly restaurants | Must exist before menu/inventory works (GT-A4: "Store not found" / "Restaurant Menu not found"). Who maps and SLA: TODO | Partial CONFIRMED | kb 2026-12-04 | Onboarding / restaurants-service team |
| How a partner is switched to async menu processing | **Config record:** `asyncMenuProcessing: true` on the POS object (`pos-providers-config`); wins when the record is valid. **Otherwise:** the hard-coded list `ClientIDsEnabledForAsyncMenuProcessing` (current list in section 6). Also requires `enableConsumers` on (section 0). | Mechanism CONFIRMED; live path TODO | kb 2026-12-25 | PG `POSSettings` (`internal/posclients/service.go`), `internal/constants/constants.go` |
| Which providers are on `eligibleProvidersForDirectMenuPush.providers` | Live list is Consul `rapido/restaurants-service/eligibleProvidersForDirectMenuPush/providers`. Local/dev sample in RS config is `["OWNLY"]` only — do not quote that as production. Empty allowlist ⇒ no direct menu push. | Key CONFIRMED; live list TODO | kb 2026-12-04 | RS helm + feature-toggles index |
| Go-live checklist and sign-off owner | TODO | TODO | | Onboarding runbook |
| When / whether the config-driven unified client is the production path | Same as section 0 | TODO | | Engineering roadmap |

## 4. Timeouts and retries

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Timeout Ownly (OMS) applies when calling PG for order create | Consul `rapido/order-management-service/timeoutsInMs/posGatewayService_sendOrderDetailsAPI` (ms). Live number: TODO | Key CONFIRMED; value TODO | kb 2026-12-04 | OMS helm `posGatewayService.sendOrderDetailsAPI` |
| Timeout PG applies when calling the partner's order endpoint | Per provider `timeoutInMs` in PG helm / unified config `orderCreate.timeoutInMs`. Live number: TODO | Mechanism CONFIRMED; value TODO | | PG provider config |
| Timeout Ownly applies to the menu-processing callback | Per provider / unified callback timeout in PG. Live number: TODO | TODO | | PG |
| Whether OMS retries order delivery to PG | Yes when Consul `rapido/order-management-service/retry/enabled` is true. Uses `PostWithRetry`: retries **immediately** (no delay) on network errors, timeouts and **5xx**. Max attempts: Consul `rapido/order-management-service/retry/maxRetries`. Partners must be idempotent on `orderId`. Placement failure after retries → order `ORDER_FAILED` + order-failed WhatsApp (GT-D9). Live enabled/maxRetries: TODO | Mechanism CONFIRMED; numbers TODO | kb 2026-12-04 | OMS helm `posGatewayService.retry`; OMS service card |
| Partner-side guidance: expected response time for order relay | Respond with 2xx as fast as practical; do not quote a SLA ms until Engineering fills it. Slow/non-2xx responses risk retries and duplicates. | Partial CONFIRMED | kb 2026-12-04 | GT-D9; Engineering for any published SLA |
| Timeout for rider-status / customer-cancel OMS→PG | Consul `.../posGatewayService_sendRiderStatusAPI` and `.../posGatewayService_customerCancelAPI`. Same shared `posGatewayService.retry` block. Rider-status and cancel failures are logged only (soft). Live numbers: TODO | Keys + criticality CONFIRMED; values TODO | kb 2026-12-04 | OMS helm + service card Depends on |
| Any rate limit on inbound partner calls | **None in PG code.** Any limit would be Kong. Live Kong limit: TODO | Partial CONFIRMED | kb 2026-12-04 | Kong rate-limiting plugin |

## 5. Order acceptance, soft/hard expiry and reminders

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Hard acceptance expiry windows | Configured per restaurant and/or POS, with a default. Consul: `orderTerminateCheck/restaurantConfirmCheck_restaurantBasedExpiry`, `_posBasedExpiry`, `_default` (seconds). Live maps: TODO | Keys CONFIRMED; values TODO | kb 2026-12-04 | OMS helm `orderTerminateCheck.restaurantConfirmCheck` |
| Soft-expiry global flag | Consul `rapido/order-management-service/orderTerminateCheck/rxSoftExpiry_isRxSoftExpiryFlowEnabled`. When off / missing in practice: hard expiry only. Catalog note: soft-expiry failure in RS evaluate falls back to scheduling hard expiry. Live on/off: TODO | Key + fail behaviour CONFIRMED; live TODO | kb 2026-12-04 | OMS `rxSoftExpiry`; OMS/RS service cards |
| Soft-expiry handlers (when flag on) | Call-center vs FOS handlers with their own `hardExpiryInSec` and `timings` under `orderTerminateCheck/rxSoftExpiry_handlers_*`. Can raise a support ticket before hard expiry. Live timings: TODO | Shape CONFIRMED | kb 2026-12-04 | OMS `rx_soft_expiry_service.go` |
| RS soft-expiry decision config (`soft-expiry-config-v1`) | config-manager type used when evaluating soft expiry. Actions: `no_ticket`, `create_ticket`, `wait_then_create_ticket`, `wait_then_hard_expire`. Not found / empty host ⇒ `no_ticket` (fails safe). City rules: TODO | Behaviour CONFIRMED; city rules TODO | kb 2026-12-04 | RS feature toggles; profiles-dashboard soft-expiry pages |
| Accept reminder interval | Consul `orderTerminateCheck/orderAcceptReminderCheckInSec_default`. Live: TODO | Key CONFIRMED | kb 2026-12-04 | OMS helm |
| When Ownly reminds or IVR-calls the restaurant | `IVRTrigger` helm/Consul block on OMS. Live schedule: TODO | TODO | | OMS `IVRTrigger` |
| What the partner should do when it receives an order that has already expired / sees ORDER_FAILED | **ORDER_FAILED:** Ownly never successfully placed with the POS (or exhausted retries) — there is nothing to accept; escalate with `orderId` if unexpected. **Expired after place:** do not continue fulfilment; treat as cancelled/expired. Exact partner UX / whether a cancel callback always arrives: confirm with Product (TODO). | Partial CONFIRMED | kb 2026-12-04 | GT-D9, GT-D10 |
| Breach thresholds for slow acceptance | TODO | TODO | | OMS Breach-Monitor docs and helm |

## 6. Feature allowlists (per partner)

The bot must not tell a partner a feature is on or off for them without a confirmed value here (except the hard-coded rows).

| Feature | Partners enabled | Status | Where to look |
|---|---|---|---|
| Restaurant cancellation after acceptance (`rxCancellationPostAcceptance.flowEnabled` / `enabledPoses`; GT-E5) | Live lists in Consul `.../rxCancellationPostAcceptance/flowEnabled` and `.../enabledPoses` (`ALL` means every POS). When flow off or POS not listed: cancel after accept rejected. When allowed: order becomes ABORTED with refund. Live list: TODO | Keys + semantics CONFIRMED; list TODO | OMS helm + feature-toggles index |
| Static masked customer phone in order relay (GT-D7) | Consul `rapido/order-management-service/identityCloakService/posesEligibleForCxStaticCallMasking`. Live: TODO | Key CONFIRMED | OMS helm |
| OTP call masking through `GET /api/v1/contact` (GT-F4) | Consul OMS `.../posesEligibleForCxOtpCallMasking` and PG `identityCloakServiceConfig.posesEligibleForCxOtpCallMasking`. Empty ⇒ every POS 403. Live: TODO | Key CONFIRMED | OMS + PG config; feature-toggles index |
| Pickup OTP in order relay (GT-D3) | Consul `otpConfig/posesAllowedForPickupOtp` and `otpConfig/restaurantIdsEligibleForPickupOtp`. Live: TODO | Keys CONFIRMED | OMS helm `otpConfig` |
| Brand order search `POST /api/v1/orders` (GT-F5) | PG `orderManagementConfig.brandIdByClientId` maps client → brand; `brandOrdersConfig.statuses` and `brandOrdersConfig.historyDays` (max 31 IST days) are server-side. Unmapped client ⇒ 403. Live maps: TODO | Keys CONFIRMED; maps TODO | PG card Feature toggles; feature-toggles index |
| Automatic re-enable from inventory `nextAvailableAt` (GT-C4) | **PETPOOJA, OWNLY, KFC, PIZZAHUT, DIGITORY** only | CONFIRMED | RS `InventorySchedulingEligiblePoses` |
| Self-delivery partners (GT-D7, GT-F2) | **JFL, EATCLUB** | CONFIRMED | OMS `SelfDeliveryPoses`; PG catalog |
| Async menu processing (hard-coded list; a valid config record overrides it) | **On both branches:** FRESHMENU, URBANPIPER, RESTROWORKS, MENTOR, DOTPE, SHEROHOME, CHAAYOS, LUCID, JFL, DIGITORY, ROYALPOS, NATURALS. **On `release` only:** FROOGAL, ONEHUB, JBMATRIX, WERAFOODS, REBELFOODS, URBANDART, TMBILL, SHADAB, EXPLOREX. **Removed from both since 2026-12-10:** KFC, PIZZAHUT (now sync unless configured) | Lists CONFIRMED 2026-12-25; which applies depends on section 0 | PG `ClientIDsEnabledForAsyncMenuProcessing` |
| In-app order actions / Call Customer for RMS (`rapido/restaurant-app-api/app/supportedPosNames`) | Live allowlist TODO. **Default when empty: OWNLY only.** Not the external POS partner API. | Default CONFIRMED; live list TODO | restaurant-app-api feature toggle |
| In-app pause/resume ordering (`storeStatus/inAppPauseResumePosNames`) | Live allowlist TODO. **Default when empty: OWNLY only.** `*` allows all. | Default CONFIRMED; live list TODO | restaurant-app-api feature toggle |
| Restaurant-details blocked update statuses (GT-A5) | PG `restaurantServiceConfig.blockedUpdateStatuses`. Default when empty: TEST_ORDER_PENDING, TEST_ORDER_PLACED, PRE_LIVE_CATALOGING, ACTIVE, INACTIVE. Live list: TODO | Default CONFIRMED; live TODO | PG card Feature toggles |

## 7. Support operations

| Item | Value | Status | Confirmed by |
|---|---|---|---|
| Escalation contact and channel for L2 | TODO | TODO | |
| Information the bot must collect before escalating (see `escalation-policy.md`) | See policy | CONFIRMED | |
| Business hours and on-call coverage for partner issues | TODO | TODO | |
| Where partners can see menu push logs (`GET /api/v1/menu-logs` exists in PG; is it exposed?) | Endpoint exists in PG (catalog: sync, used by internal runbook / dashboard). Partner exposure / Kong route: TODO. Bot must not assume partners can call it (GT-B9). See PG card Runbook / profiles-dashboard POS logs. | Partial CONFIRMED | kb 2026-12-10 |
| Support SLA to quote to partners | TODO | TODO | |
| Internal ops tool for POS config / soft-expiry changes | **profiles-dashboard** (Google SSO, RBAC; card from `master` 2026-12-18). Not partner-facing. Includes POS config request/approve/reject, POS providers, POS test restaurant / logs, and soft-expiry remote-config pages. Depends on PG hard for POS config pages. | CONFIRMED | kb 2026-12-10 |

## 8. Data the bot can ask the partner for, per question type

Keep this list in sync with `escalation-policy.md`.

- Any call problem: endpoint, timestamp with time zone, HTTP status, response body, `orderId` or `restId`, and the request id from `callbackUrl` for menu pushes. Never ask for the auth key itself.
- Store stays closed: the `nextAvailableAt` value sent and the time it was sent.
- Menu failures: the `restId`, the push time and whether the partner is sync or async.
- Order not received / ORDER_FAILED: `orderId`, time Ownly should have called, whether the partner endpoint returned 2xx.
