# Ops facts for the L1 support bot (to be filled in by a human)

Purpose: values the code does not contain, because they live in Consul, Vault, helm, Kong or the network layer. The bot may quote only what is filled in here. Anything left as `TODO` means "the bot must escalate, not guess".

How to use:
- Fill each `Value`. Put the date and your name in `Confirmed by`. Re-confirm after any infra change.
- Do not paste secrets. Write where a secret is stored, not its value.
- `Where to look` points to the config key or file that holds the value. All paths are repo-relative to the service named.
- Basis: production is the `release` branch. Behavior that is only on `master` is marked in `ground-truth.md` as `MASTER_ONLY`.

Status legend: `TODO` (blank), `CONFIRMED`, `NOT_APPLICABLE`.

---

## 1. Environments and hosts

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Sandbox / staging base URL for partners | TODO | TODO | | Kong route config; infra team |
| Production base URL for partners | TODO | TODO | | Kong route config; infra team |
| Is there a partner-facing sandbox with test restaurants? | TODO | TODO | | Onboarding runbook |
| Test restaurant and test order process (test orders are auto-aborted on acceptance, see GT-E6) | TODO | TODO | | Onboarding runbook |
| Public status page or incident channel partners can follow | TODO | TODO | | Support |
| The docs use `https://api.baseurl.com` as a placeholder. Real base URL to tell partners | TODO | TODO | | Kong |

## 2. Authentication and credentials

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Header the partner sends on `item-status`: `key` or `Authorization` (docs say `Authorization`; code has no Basic Auth path, see GT-A1) | TODO | TODO | | Kong route and plugin config for `/api/v1/item-status` |
| Can the same key be used on all endpoints? | TODO | TODO | | Kong consumer / ACL setup |
| How a partner requests credentials and who issues them | TODO | TODO | | Onboarding runbook |
| How long issuance takes | TODO | TODO | | Onboarding runbook |
| Key rotation: process, who to contact, whether old and new keys overlap | TODO | TODO | | Kong; security team |
| What Ownly sends to the partner for auth on outbound calls (header name, scheme). It is configured per partner in helm, see GT-A2 | TODO per partner | TODO | | `pos-gateway` `helm-charts/pos-gateway/conf/application.yaml` and `internal/config/config.go`, provider block |
| IP allowlisting: does Ownly call from fixed IPs, and does Ownly require partner IPs | TODO | TODO | | Infra / network team |
| TLS requirements for partner endpoints | TODO | TODO | | Infra |

## 3. Onboarding and go-live (production is code-based on `release`, see GT-A3)

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Steps and owner to add a new partner on production (code change, constants, helm config, deploy) | TODO | TODO | | `pos-gateway` `docs/add-new-unified-pos-instructions.md` |
| Typical lead time from "partner ready" to "live on production" | TODO | TODO | | Engineering |
| How a partner's store ids get mapped to Ownly restaurants, who does it, how long it takes (see GT-A4) | TODO | TODO | | Onboarding / restaurants-service team |
| How a partner is switched to async menu processing (hard-coded list `ClientIDsEnabledForAsyncMenuProcessing`) | TODO | TODO | | `pos-gateway` `internal/constants/constants.go` |
| Go-live checklist and sign-off owner | TODO | TODO | | Onboarding runbook |
| When the master-only config-driven unified client / self-service config flow will ship to `release` | TODO | TODO | | Engineering roadmap |

## 4. Timeouts and retries

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| Timeout Ownly applies when calling the partner's order endpoint | TODO | TODO | | `pos-gateway` provider config `timeoutInMs` per API (helm `application.yaml`) |
| Timeout Ownly applies to the menu-processing callback | TODO | TODO | | same |
| Whether OMS retries order delivery to `pos-gateway`, and how many times (retries are immediate, on network errors, timeouts and 5xx; see GT-D9) | TODO | TODO | | `order-management-service` `POSGatewayService.Retry` (`enabled`, `maxRetries`) in helm `application.yaml` |
| Partner-side guidance: expected response time for order relay | TODO | TODO | | Engineering |
| Timeout and retry for rider-status and customer-cancel calls to the partner | TODO | TODO | | `order-management-service` `POSGatewayService.SendRiderStatusAPI` and related |
| Any rate limit on inbound partner calls (none in `pos-gateway` code; Kong may have one) | TODO | TODO | | Kong rate-limiting plugin |

## 5. Order acceptance, expiry and reminders

| Item | Value | Status | Confirmed by | Where to look |
|---|---|---|---|---|
| How long a restaurant has to accept an order before it expires, per partner | TODO | TODO | | `order-management-service` `GetRestaurantConfirmExpiryInSec` (helm `application.yaml`) |
| Whether soft-expiry flow applies, and the soft/hard windows | TODO | TODO | | `shouldUseRxSoftExpiryFlow`, `hardExpiryInSecForHandler` |
| When Ownly reminds or calls the restaurant (IVR) | TODO | TODO | | `IVRTrigger` config (helm) |
| What the partner should do when it receives an order that has already expired | TODO | TODO | | Product / engineering |
| Breach thresholds for slow acceptance | TODO | TODO | | `order-management-service/docs/Breach-Monitor/readme.md` and helm |

## 6. Feature allowlists (per partner)

The bot must not tell a partner a feature is on or off for them without a value here.

| Feature | Partners enabled | Status | Where to look |
|---|---|---|---|
| Restaurant cancellation after acceptance (`FlowEnabled`, `EnabledPoses`; see GT-E5) | TODO | TODO | OMS `RxCancellationPostAcceptance` |
| Static masked customer phone in order relay (see GT-D7) | TODO | TODO | OMS `IdentityCloakService.PosesEligibleForCxStaticCallMasking` |
| OTP call masking through `GET /api/v1/contact` (see GT-F4) | TODO | TODO | `pos-gateway` `PosesEligibleForCxOtpCallMasking`; OMS `IdentityCloakService.PosesEligibleForCxOtpCallMasking` |
| Pickup OTP in order relay (see GT-D3) | TODO | TODO | OMS `OtpConfig.PosesAllowedForPickupOtp`, `RestaurantIdsEligibleForPickupOtp` |
| Automatic re-enable from inventory `nextAvailableAt` (hard-coded: PETPOOJA, OWNLY, KFC, PIZZAHUT, DIGITORY; see GT-C4) | Fixed in code | CONFIRMED | `restaurants-service` `InventorySchedulingEligiblePoses` |
| Self-delivery partners (hard-coded: JFL, EATCLUB; see GT-D7, GT-F2) | Fixed in code | CONFIRMED | OMS `SelfDeliveryPoses` |

## 7. Support operations

| Item | Value | Status | Confirmed by |
|---|---|---|---|
| Escalation contact and channel for L2 | TODO | TODO | |
| Information the bot must collect before escalating (see `escalation-policy.md`) | See policy | CONFIRMED | |
| Business hours and on-call coverage for partner issues | TODO | TODO | |
| Where partners can see menu push logs (`GET /api/v1/menu-logs` exists in `pos-gateway`; is it exposed to partners?) | TODO | TODO | |
| Support SLA to quote to partners | TODO | TODO | |

## 8. Data the bot can ask the partner for, per question type

Keep this list in sync with `escalation-policy.md`.

- Any call problem: endpoint, timestamp with time zone, HTTP status, response body, `orderId` or `restId`, and the request id from `callbackUrl` for menu pushes. Never ask for the auth key itself.
- Store stays closed: the `nextAvailableAt` value sent and the time it was sent.
- Menu failures: the `restId`, the push time and whether the partner is sync or async.
