# Ownly POS integration: ground truth (production = `release`)

Purpose: what the code really does, so the L1 support bot never repeats a documentation error.
Where this file and `index.html` / `markdown-export/` disagree, **this file wins**.

## How to read this file

- **Basis**: every entry was checked against `origin/release` of `pos-gateway` (head `1d63b1e`, 2026-10-19), `order-management-service` (head `a7109dcb`, 2026-11-20) and `restaurants-service` (head `43362377`, 2026-11-17), read from the local clones. The refs were not freshly fetched, so re-verify before relying on anything time-sensitive.
- **OMS** = `order-management-service`. **RS** = `restaurants-service`. **PG** = `pos-gateway`.
- File paths are repo-relative and given without line numbers because release moves; search for the symbol named.

### Tags

| Tag | Meaning | What the bot does |
|---|---|---|
| `DOC_BUG` | Docs state something the code contradicts. | Answer with the code behavior. Never quote the docs value. |
| `DOC_AHEAD_OF_CODE` | Docs describe a feature that is not in release code. | Say it is not available yet. Do not tell partners to send or expect it. Escalate if the partner depends on it. |
| `OMITTED` | Real behavior the docs do not mention. | Use it for triage and explain it. |
| `CONFIG_DRIVEN` | Depends on Consul/helm/Vault values that are not in the repos. | Do not state a number. Escalate or use `ops-facts.md`. |
| `MASTER_ONLY` | Exists on `master` but not on `release`. | Do not describe as live. |

---

## A. Authentication and onboarding

### GT-A1 `DOC_BUG` Inbound auth is the `key` header for every endpoint
- Partners authenticate to Ownly with a `key` header. Kong validates it and injects `x-consumer-username`, which PG reads as the client ID (`getXConsumerUserName` in `internal/posgateway/handler/helper.go`).
- There is **no Basic Auth code path** in PG. The docs' opening line "Downstream systems authenticate with Basic Auth" and the table row giving `POST /api/v1/item-status` an `Authorization` header are not backed by code.
- Not confirmable from the repos: whether Kong's route for `item-status` is configured with a different plugin. If a partner asks, say "use `key`" and escalate only if `key` is rejected on `item-status`.

### GT-A2 `OMITTED` Outbound auth (Ownly to the partner) is helm-configured per provider
- On release each partner is a hard-coded provider: a client under `internal/posclients/<provider>/`, constants in `internal/constants/constants.go` and a config block in `internal/config/config.go` plus helm values.
- The auth header name and value are configured per provider (see `docs/add-new-unified-pos-instructions.md`: header name is usually `Authorization`, value includes the prefix such as `Bearer ...`).
- Consequence: the partner's own auth scheme for calls from Ownly is whatever Ownly engineering configured at onboarding. The bot must not promise a particular scheme.

### GT-A3 `OMITTED` + `MASTER_ONLY` Partner onboarding on production needs a code change and deploy
- Release has no `internal/configadmin`, no `internal/serviceclients/kong` and no generic `internal/posclients/unified` client. These exist only on `master` (added after 2026-10-19).
- Async menu processing on release is the hard-coded list `ClientIDsEnabledForAsyncMenuProcessing` in `internal/constants/constants.go`. A new partner is async only after a code change.
- The self-service config-request / approval flow, Kong consumer provisioning and `asyncMenuProcessing` flag exist on master only. The bot must not describe them as live. Any "when will my key / credentials / sandbox be ready" question is an escalation.

### GT-A4 `OMITTED` Store mapping must exist before any push works
- Menu push: if the restaurant is not mapped for the POS, PG returns HTTP 400 `{"error":"Store not found"}`. RS returns 404 "Restaurant not found" when the PG lookup passes but RS cannot resolve it.
- Inventory push: RS returns 400 "Restaurant Menu not found".
- Triage: this is almost always "Ownly has not mapped your store id yet" or "the store id sent does not match the mapped id", not a partner payload bug. Collect the store id (`restaurant.providerId` / `restId`) and escalate to onboarding.

---

## B. Menu push (`POST /api/v1/menu`)

### GT-B1 `DOC_BUG` Success messages differ from the docs
- Sync partners: HTTP 200 `{"message":"Menu processed successfully"}`.
- Async partners: HTTP 200 `{"message":"Menu request is queued for processing"}`. This only means the request was queued, not that the menu is live.
- The docs' "Menu published successfully" is wrong. The bot should not quote exact strings as guaranteed.

### GT-B2 `DOC_BUG` Error bodies use `error`, not `message`/`code`
- Typical failures return `{"error":"<text>"}` (400 "Client ID is required", 400 "Invalid request", 400 "Store not found", 400 "Callback URL is required for async processing", 500 "Failed to queue menu request").
- Sync validation failures return `{"error": <object>}` where the object is the gateway status error with a `data` payload listing the failing fields.

### GT-B3 `OMITTED` Sync vs async is per partner, and `callbackUrl` is only required for async partners
- Async is decided by `ClientIDsEnabledForAsyncMenuProcessing` (see GT-A3). Async partners without `callbackUrl` get 400 "Callback URL is required for async processing".
- Sync partners get validation results directly in the HTTP response.

### GT-B4 `OMITTED` Callback payload and request id
- The callback body is `{restId, requestId, success, errorMsgs?, data?}` (type `MenuProcessingStatus`).
- The request id is taken from an explicit request id when present, otherwise from the **last path segment of `callbackUrl`** (`extractIDFromURL` in `internal/posgateway/handler/helper.go`). A `callbackUrl` that does not end with the request id yields a wrong or empty `requestId`.
- `restId` is also sent; the docs do not list it.
- A callback failure is logged to the menu push log with the code `error_sending_menu_processing_status`. I found no retry logic in the callback path, so treat a failed callback as lost and ask the partner to re-push if they did not receive it. The timeout is `CONFIG_DRIVEN`.

### GT-B5 `DOC_BUG` Validation rules the docs omit or contradict
Checked in `internal/validation/menu/menu.go` and `internal/constants/constants.go`.
- Names: rejected if empty or longer than **100** characters (`MaxNameLength`). Descriptions: longer than **2000** rejected. RS applies a second-stage limit of **200** for names (`internal/validation/live_menu_push_validation.go`); the PG limit of 100 is the one partners hit first.
- `foodType` is **case-sensitive**. Allowed: `veg`, `non veg`, `egg`, `vegan`, `not Specified`. The docs' add-on sample values `Veg` and `non Veg` are rejected.
- Charge `type` allowed values: `FIXED_PER_CART`, `FIXED_PER_QUANTITY`, `PERCENTAGE_PER_CART`, `PERCENTAGE_PER_QUANTITY`, `FIXED`, `PERCENTAGE`. The docs list only `FIXED` and `PERCENTAGE`.
- A category cannot hold both items and subcategories, and cannot be empty of both.
- Prices cannot be nil or negative. Circular variant-group references are rejected. Negative tax or charge values are rejected.
- Add-on groups: max must be greater than 0, and max cannot be below min; the group must contain at least min add-ons.
- Prices are truncated to 2 decimals. A `markupPrice` equal to `price` is nulled out. Empty timing slots default to 00:00 to 23:59.
- Fields the docs call "Required" but PG does not enforce include `imageUrl`, `inStock` and `billComponents`. Do not tell partners their push failed because of these.

### GT-B6 `DOC_BUG` `ignoreOn.tax` does not mean "no tax is added"
- In RS (`normalizeTaxInclusivePrices` in `internal/validation/live_menu_push_validation.go`), items with `ignoreOn.tax` are treated as **tax-inclusive**. RS divides the price by (1 + sum of the item's tax rates) and rounds up to the paisa, then clears the flag.
- RS also injects default taxes (`default_sgst_2.5`, `default_cgst_2.5`, and a 9% pair) and assigns default tax ids to items that have none.

### GT-B7 `OMITTED` Validation failure can change the restaurant's status
- A failed second-stage validation can move the restaurant to `MENU_CORRECTION_REQUIRED` (constant `RestaurantStatusMenuCorrectionRequired` in RS `internal/constants/constants.go`). The docs do not say this.

### GT-B8 `OMITTED` JSON field casing for add-on groups
- Go decoding is case-insensitive, so `addOnGroupIds` and `addonGroupIds` both work inbound. Fields that PG does not know are silently ignored, not rejected.

---

## C. Inventory and store status

### GT-C1 `DOC_BUG` Store-status `nextAvailableAt` is milliseconds, not seconds
- RS compares `nextAvailableAt` with `time.Now().UnixMilli()` and schedules the re-enable after `(nextAvailableAt - now) / 1000` seconds (`UpdateRestaurantStatus` in `internal/restaurants/service/service.go`).
- The docs' store-status table says "Unix timestamp, in seconds". That is wrong. A partner who sends seconds sends a value far in the past, so no auto re-enable is scheduled and the store stays closed until someone reopens it.
- First triage question for "my store stayed closed": what unit / how many digits is `nextAvailableAt`? Correct values have 13 digits.
- The inventory section of the docs was already corrected to milliseconds on 2026-11-12 (commit `3ae09c2`).

### GT-C2 `OMITTED` Store-status guards
- Archived restaurants are blocked from status updates.
- Scheduled updates are ignored if the stored `nextAvailableAt` differs from the one in the scheduled request (a newer manual change wins).
- Store-status success returns the plain message `success` for generic providers.

### GT-C3 `DOC_BUG` Inventory response codes and messages
- Success: HTTP 200 `{"message":"All inventory updates processed successfully"}`.
- Partial success: HTTP **207** `{"message":"Partial success: X/Y updates succeeded"}`. The docs do not mention 207. Re-send the failed updates; the response does not say which ones failed (check the PG logs, which is an escalation).
- `PETPOOJA` gets a different success body (`{"code":200,"status":"success","message":"Stock status updated successfully"}`); this does not apply to other partners.
- Async inventory: HTTP 200 `{"message":"Inventory request is queued for processing"}`.
- The docs' "Item Inventory updated successfully" is wrong.

### GT-C4 `OMITTED` `nextAvailableAt` on inventory only auto-restocks for a short list of providers
- Scheduled re-enable applies only to `InventorySchedulingEligiblePoses` in RS `internal/constants/constants.go`: `PETPOOJA`, `OWNLY`, `KFC`, `PIZZAHUT`, `DIGITORY`.
- For any other partner `nextAvailableAt` on item-status is stored but does not schedule a restock. The partner must send the in-stock update itself.

### GT-C5 `OMITTED` Bug: the user-facing "Available at ..." message is always empty
- `FormatNextAvailableAtMessage` in RS `internal/types/common/unified.go` documents epoch-millis input but calls `time.Unix(nextAvailableAt, 0)`. With a millisecond value the date is tens of thousands of years away, so the 48-hour guard returns an empty string. The only caller is `internal/restaurants/service/helper.go` (item metadata message).
- The unit test `unified_next_available_test.go` on release passes `UnixMilli()` values and expects text like "Available at 3PM today", while the function formats with `3:04 PM`. The function and its test disagree. I read this and did not run the tests. See `engineering-followups.md` item E6.
- This affects only the internal/consumer-facing availability message, not the scheduling in GT-C1.

---

## D. Order relay (Ownly to the partner, `POST /api/v1/order/`)

### GT-D1 `DOC_BUG` Tax liability value and key name
- Taxes carry `liabilityOn` (JSON). Value for restaurant-liable taxes is **`"merchant"`** (`TaxLiabilityRestaurant` in PG `internal/constants/constants.go`), not `"restaurant"`. Other constants: `vendor`, `aggregator`.
- Charges also use `liabilityOn` and are hard-coded to `"aggregator"`.
- The docs use `liability_on` in the charges table and in the sample, and `restaurant` as a value. Both are wrong.

### GT-D2 `DOC_AHEAD_OF_CODE` `payment.amountPaid` is always 0
- PG sets `AmountPaid: 0` in `TransformOrder` (`internal/posgateway/handler/transformer.go`). The docs show 565.0 and mark it required.
- Payment mode is `online`, or `OWNLY` for DOTPE. The order-level validator in `internal/validation/order/order.go` that would enforce `amountPaid == total` is never called (dead code).
- Bot: partners cannot rely on `amountPaid`; they should use `orderInfo.total`.

### GT-D3 `DOC_AHEAD_OF_CODE` `otp.drop` never reaches the partner
- OMS builds both `pickup` and `drop` OTPs (`place_order_service.go`), but PG's `orders.OTP` (`internal/types/orders/pos-unified-order.go`) has only `pickup`. The `drop` value is dropped in transformation.
- `pickup` is only generated for POSes or restaurants on an OMS allowlist and after a geo check (`CONFIG_DRIVEN`).

### GT-D4 `DOC_AHEAD_OF_CODE` Fields the docs describe that release does not send
- `prepTimeDetails`, `items[].itemDiscounts`, `variants[].discountAmount`: not in any release code for generic partners.
- `itemDiscounts` exists only on unmerged PG branches `refactor/item-lvl-discount` and `refactor/item-lvl-discount-staging`.
- What partners actually get instead: per-item `offers[]` (applied offers from OMS: `offerId`, `offerType`, `discountMode`, `discountValue`, `offerPrice{itemOfferPrice, itemListedPrice, variantOfferPrices}`). Order-level `discounts` carry brand-sponsored cart discounts only. `unitPrice` is the updated (post-offer) price.
- The docs' statement that `unitPrice` is the pre-discount price when `itemDiscounts` exist is therefore not true on release.

### GT-D5 `DOC_AHEAD_OF_CODE` `customer.lastName`
- The docs mark `customer.lastName` required. For generic partners PG sets only `customer.firstName` (the full customer name). `lastName` is populated only in the JFL and KFC transformers.

### GT-D6 `DOC_BUG` `deliveryMode`
- Release sends `delivery` except for DOTPE, which gets `self_delivery`. Other self-delivery partners (`SelfDeliveryPoses` in OMS: `JFL`, `EATCLUB`) are not signalled through this field for generic partners.

### GT-D7 `OMITTED` Customer phone is blank unless masked-number delivery applies
- OMS (`place_order_service.go`, `buildOrderWithMaskedCustomerContact`) replaces the customer phone with a masked number **only** for POSes in `IdentityCloakService.PosesEligibleForCxStaticCallMasking`. For all other non-self-delivery POSes the phone sent is an empty string, and POSes in `PosesEligibleForCxOtpCallMasking` are expected to call `GET /api/v1/contact` instead.
- Self-delivery POSes (`JFL`, `EATCLUB`) skip masking and receive the real number.
- Which POS is on which list is `CONFIG_DRIVEN`; escalate "why is the phone empty" with the POS name.

### GT-D8 `OMITTED` `orderId` sent to the partner is the display order number
- `BookingOrderId` is the order number (`GetDisplayOrderId` in OMS). OMS accepts either the Mongo id or the order number back (`BuildOrderLookUpFilter`). Partners must echo the same `orderId` they received.

### GT-D9 `OMITTED` The partner must answer order relay with 2xx synchronously
- If the POS call fails or times out, PG returns HTTP 500 to OMS, and OMS's order placement path returns an error and does not proceed to schedule acceptance expiry (`place_order_service.go`). The PG-to-POS call itself is a single attempt.
- OMS to PG uses `PostWithRetry` (`internal/utils/http_client.go`): when retries are enabled in config it retries immediately, with no delay, on network errors, timeouts and 5xx responses. So a POS failure can lead to the same order being sent to the POS again. Partners must be idempotent on `orderId`. Whether retries are enabled and how many (`POSGatewayService.Retry`) is `CONFIG_DRIVEN`.

### GT-D10 `OMITTED` What happens when the partner does not accept
- On a successful relay OMS schedules an acceptance-expiry job, reminders, optional IVR calls to the restaurant and breach checks. All durations are `CONFIG_DRIVEN` (Consul / helm). Do not state a number.

---

## E. Order status exchange (`POST /api/v1/order-status`)

### GT-E1 `DOC_BUG` Request key names
- The inbound struct (`OrderStatusUpdateRequest` in PG `internal/types/common/order-status.go`) reads `orderId`, `status`, `restaurantId`, `restaurantDetails`, `reason`, `metadata`.
- The docs' `restId` is silently dropped. Use `restaurantId`.
- The auto-accept flag is `metadata.isAutoAccepted` (boolean). The docs' changelog calls it `meta`.
- The only hard check in the handler is a non-empty `orderId`.

### GT-E2 `DOC_AHEAD_OF_CODE` `reasonDetails`, `finalPrepTime`, `ioos`
- None of these is read anywhere in release code. `reason` is free text; there is **no enum validation**, despite the docs' "Only the documented enum values are accepted".
- The `ioos` block was already removed from the docs on 2026-11-12 (commit `3ae09c2`, "revert-unimplemented-changes"), but the changelog still mentions it.

### GT-E3 `OMITTED` Routing and idempotency
- `FOOD_READY` is sent to OMS `/orders/:id/food-ready`; every other status to `/restaurant-status` (`internal/serviceclients/order-management/client.go`).
- A repeated `RESTAURANT_ACCEPTED` is idempotent: OMS returns the existing status.
- Orders in a terminal state reject updates with HTTP 400 `order_invalid_state`.

### GT-E4 `OMITTED` Unknown status strings are accepted and written onto the order
- `resolveNonAcceptStatusUpdate` in OMS `restaurant_status_service.go` only special-cases `POS_ORDER_CREATE_SUCCESS`, `POS_ORDER_CREATE_FAILED` and `RESTAURANT_CANCELLED`. Any other string, including typos and `CUSTOMER_CANCELLED` sent by the partner, is written as the order status with an empty event type.
- Triage: if an order shows an odd status name, check what the partner sent.

### GT-E5 `OMITTED` `RESTAURANT_CANCELLED` after acceptance is conditional
Allowed only when all of these hold (`restaurant_cancel_post_accept_service.go`, `RxCancellationPostAcceptance` config):
1. The feature flag `FlowEnabled` is on.
2. The partner's POS is in `EnabledPoses` (or the list contains `ALL`).
3. No `FOOD_READY` event exists for the order.
4. The order status is `RESTAURANT_ACCEPTED`, `RIDER_ASSIGNED` or `RIDER_AT_STORE`.

Otherwise the call returns HTTP 400 `order_invalid_state` "cannot be cancelled by restaurant after acceptance". Items 1 and 2 are `CONFIG_DRIVEN`; escalate if conditions 3 and 4 are fine.

### GT-E6 `OMITTED` Test orders are auto-aborted on acceptance
- When a restaurant accepts a test order, OMS aborts it (`TEST_ORDER_ABORTED`) and notifies the partner through the customer-cancel call.

### GT-E7 `DOC_BUG` Response message
- Success message is "Order status updated successfully" (`handler/handler.go` and `service/service.go` in PG). The docs' "Order Status exchanged successfully" is wrong. The customer-cancel endpoint returns "Customer cancel status updated successfully".

---

## F. Rider status, customer cancel, call masking

### GT-F1 `DOC_BUG` Rider status enum
- Enum values use underscores: `OUT_FOR_DELIVERY`. The docs' sample `OUT-FOR-DELIVERY` is wrong.

### GT-F2 `OMITTED` When rider status is not sent
- OMS does not send rider status for provider `OWNLY` or for self-delivery orders (`IsSelfDeliveryOrder`: `JFL`, `EATCLUB`).
- `EXPIRED` and `ABORTED` are mapped to `CUSTOMER_CANCELLED` on the rider-status call; the docs list only five rider statuses. (Read on `master`; not re-verified line by line on `release`. The skip conditions above were verified on `release`.)
- Rider phone: no masking logic exists in these repos for the rider-status payload. Whatever OMS has stored is sent. Do not promise a masked rider number.

### GT-F3 `OMITTED` Customer cancellation call
- OMS also calls the partner's customer-cancel endpoint (separate from the order-status endpoint) with status `CUSTOMER_CANCELLED` and, for aborts, reason "Order aborted". The partner must handle both.

### GT-F4 `OMITTED` Call masking `GET /api/v1/contact`
- Only `from=restaurant` and `to=customer` are valid. `orderId`, `from` and `to` are required (HTTP 400 otherwise, `internal/validation/contact/contact.go`).
- The caller's client id must be in `PosesEligibleForCxOtpCallMasking`, otherwise HTTP **403** "Access denied.". This is `CONFIG_DRIVEN`.
- If the identity-cloak service fails or returns an empty number/OTP the API returns HTTP 500 "Failed to fetch contact details".

---

## G. Cross-cutting

### GT-G1 `CONFIG_DRIVEN` Not answerable from the repos
Do not state values for: base URLs / environments, timeouts, retry counts, acceptance and expiry windows, breach thresholds, IVR timing, IP allowlists, Kong route and plugin configuration, whether a specific partner is on a masking or post-accept allowlist, rate limits (none exist in PG; any limit would be at the gateway layer).

### GT-G2 `OMITTED` Time zone
- Scheduling and user-facing time messages in RS use IST (`Asia/Kolkata`). Timestamps on the wire are epoch values; see GT-C1 for units.

### GT-G3 `DOC_BUG` Docs internal contradictions to resolve in the docs PR
- Auth intro says Basic Auth; every contract uses `key` except inventory (`Authorization`). See GT-A1.
- Store-status `nextAvailableAt` says seconds; inventory says milliseconds. See GT-C1.
- Charges table uses `liability_on`; taxes table uses `liabilityOn`. See GT-D1.
- The changelog still lists `ioos`, `prepTimeDetails`, `finalPrepTime`, `reasonDetails` and `itemDiscounts` as shipped. See GT-D4, GT-E2.

## Where each entry's evidence lives (quick index)

| Entry | Repo | Symbol or file to search |
|---|---|---|
| GT-A1 | PG | `getXConsumerUserName` (`handler/helper.go`) |
| GT-A3 | PG | `ClientIDsEnabledForAsyncMenuProcessing` (`constants/constants.go`); absence of `internal/configadmin` |
| GT-B1, B2, B3 | PG | menu route in `handler/routes.go` |
| GT-B4 | PG | `handlerCallbackProcessing`, `extractIDFromURL` (`handler/helper.go`) |
| GT-B5 | PG | `validation/menu/menu.go`, `AllowedFoodTypes`, `AllowedChargeTypes`, `MaxNameLength` |
| GT-B6, B7 | RS | `normalizeTaxInclusivePrices`, `RestaurantStatusMenuCorrectionRequired` |
| GT-C1, C2 | RS | `UpdateRestaurantStatus` in `restaurants/service/service.go` |
| GT-C3 | PG | inventory handler in `handler/handler.go` (200 / 207) |
| GT-C4 | RS | `InventorySchedulingEligiblePoses` |
| GT-C5 | RS | `FormatNextAvailableAtMessage` (`types/common/unified.go`) |
| GT-D1, D2, D5, D6 | PG | `TransformOrder` (`handler/transformer.go`), `types/orders/pos-unified-order.go` |
| GT-D3 | OMS + PG | `place_order_service.go`; `orders.OTP` |
| GT-D7, D8, D9, D10 | OMS | `place_order_service.go`, `helper.go` (`buildOrderWithMaskedCustomerContact`) |
| GT-E1, E2 | PG | `types/common/order-status.go` |
| GT-E3 | PG + OMS | `serviceclients/order-management/client.go`; `restaurant_status_service.go` |
| GT-E4 | OMS | `resolveNonAcceptStatusUpdate` |
| GT-E5 | OMS | `restaurant_cancel_post_accept_service.go` |
| GT-E6 | OMS | `abortTestOrderAndSkipDispatchOnRestaurantAccept` |
| GT-F1 to F3 | OMS | `rider_status_service.go`, `customer_cancellation_service.go` |
| GT-F4 | PG | `validation/contact/contact.go` |
