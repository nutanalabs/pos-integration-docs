# Ownly POS Integration Documentation Archive

# Ownly POS Integration Documentation

> Exported from the latest documentation (v2).

## Overview
Push your menu, receive orders and keep order status in sync. The guides explain what each integration does; the API reference gives every contract.

## Build the integration in this order.

  1. Authenticate your requests.Authentication
  2. Push your menu and handle the processing callback.Menu push
  3. Expose the order endpoint and receive orders.Order relay
  4. Send accepted, cancelled and food ready; receive customer cancellations.Order status exchange
  5. Expose the rider status endpoint and, if you need to call customers or riders, use call masking.Rider status
  6. Keep stock and store availability current.Inventory update



## Follow one order through both systems.

How an order moves between Ownly and your downstream system, from the new order to delivery.

## These calls cover the whole integration.

POST/api/v1/menuPush the full menuOwnlyPOST/api/v1/item-statusUpdate stock for items, variants and add-onsOwnlyPOST/api/v1/order/Receive a new order from OwnlyYour POSPOST/api/v1/order-statusExchange accepted, ready and cancelledBothGET/api/v1/contactGet a masked number and OTP for a callOwnlyPOST<upstream-host>/api/v1/rider-statusReceive rider assignment through deliveryYour POSPOST/api/v1/store-statusTurn ordering on or off for a storeOwnly

## Authentication
Downstream systems authenticate with the auth key Ownly issues to you. Each contract lists the request header it expects.

### Key header

Auth key

key: <your-auth-key>

**Send what each contract lists.** Inventory update documents the `Authorization` header; every other call documents the `key` header. Keep both server-side and never ship them in a client app or a repository.

## Which header each call uses

Endpoint| Header| Called by  
---|---|---  
`POST /api/v1/menu`| `key`| Your POS  
`POST /api/v1/item-status`| `Authorization`| Your POS  
`POST /api/v1/store-status`| `key`| Your POS  
`POST /api/v1/order-status`| `key`| Both  
`GET /api/v1/contact`| `key`, plus Accept: application/json| Your POS  
`POST /api/v1/order/`| `key`| Ownly  
`POST <upstream-host>/api/v1/rider-status`| `key`| Ownly

## Guides
The document is a reference for downstream systems integrating with Ownly for menu, order, order status exchange, item inventory and restaurant status.  
  
## Menu integration

Populate a restaurant's menu on Ownly by pushing it from your system. There are no partial updates: every push replaces the existing menu with the new version.

### Ownly exposes

An endpoint to publish the menu.

POST /api/v1/menu

## Order relay

Every time a customer places an order, Ownly relays the order details to your system.

### You expose

An endpoint that receives the order from Ownly.

POST /api/v1/order/

## Order status exchange

Once an order is placed it goes through a life cycle, and both systems exchange its status.

Your system pushes order acceptance, order rejection and food ready to Ownly. Ownly pushes the customer cancellation and the rider updates, from assignment to delivery, to your system.

### Ownly exposes

An endpoint to receive acceptance, cancellation and food ready from your system.

POST /api/v1/order-status

### You expose

An endpoint to receive the customer cancellation from Ownly.

POST /api/v1/order-status

### You also expose

An endpoint for rider status updates.

POST <upstream-host>/api/v1/rider-status

## Item inventory

Update the stock status of an item, add-on or variant. Your system calls Ownly with the stock details.

### Ownly exposes

An endpoint for item inventory status updates.

POST /api/v1/item-status

## Restaurant status

Switch a store on or off. Use it to take a restaurant offline when the kitchen is closed or overwhelmed.

### Ownly exposes

An endpoint to update store availability.

POST /api/v1/store-status

## Call masking

Retrieve a masked contact number and an OTP to start a call between two parties on an order, for example from the restaurant to the customer.

### Ownly exposes

An endpoint that returns a masked number and OTP.

GET /api/v1/contact

## Order life cycle

The calls an order passes through, in order. The last two rows are alternatives that can end an order early.

Step| Sent from and to| Call and value  
---|---|---  
Order placed| Ownly→Your POS| `POST /api/v1/order/`  
Sends `status: placed`  
Order accepted| Your POS→Ownly| `POST /api/v1/order-status`  
Sends `RESTAURANT_ACCEPTED`  
Food ready| Your POS→Ownly| `POST /api/v1/order-status`  
Sends `FOOD_READY`  
Rider assigned| Ownly→Your POS| `POST <upstream-host>/api/v1/rider-status`  
Sends `RIDER_ASSIGNED`  
Rider at store| Ownly→Your POS| `POST <upstream-host>/api/v1/rider-status`  
Sends `RIDER_AT_STORE`  
Out for delivery| Ownly→Your POS| `POST <upstream-host>/api/v1/rider-status`  
Sends `OUT_FOR_DELIVERY`  
Reached drop location| Ownly→Your POS| `POST <upstream-host>/api/v1/rider-status`  
Sends `REACHED_DROP_LOCATION`  
Delivered| Ownly→Your POS| `POST <upstream-host>/api/v1/rider-status`  
Sends `DELIVERED`  
Restaurant cancels Alternative| Your POS→Ownly| `POST /api/v1/order-status`  
Sends `RESTAURANT_CANCELLED`  
Customer cancels Alternative| Ownly→Your POS| `POST /api/v1/order-status`  
Sends `CUSTOMER_CANCELLED`  
  
Ready to build? Open the API reference.

## API reference
The Ownly API is organised around REST. Every call, grouped by what it manages.

## Conventions

Request and response bodies in the samples are JSON. Examples that name a host use `https://api.baseurl.com` as a placeholder; replace it with the base URL for your integration. Rider status is the exception: it lives on your own host, shown as `<upstream-host>`.

### Success

200A JSON body with a `message`.

### Failure

400A JSON body with an error message. The field is `error` or `message` as each contract shows.

### Auth

The `key` header on most calls, `Authorization` on inventory. See Authentication.

## Endpoints by group

Menu management

POST/api/v1/menuPush the full menuOwnlyPOST/api/v1/item-statusUpdate stock for items, variants and add-onsOwnly

Order management

POST/api/v1/order/Receive a new order from OwnlyYour POSPOST/api/v1/order-statusExchange accepted, ready and cancelledBothGET/api/v1/contactGet a masked number and OTP for a callOwnly

Rider management

POST<upstream-host>/api/v1/rider-statusReceive rider assignment through deliveryYour POS

Store management

POST/api/v1/store-statusTurn ordering on or off for a storeOwnly

**Looking for one call?** Search all endpoints by path, name or parameter.

## Menu push
Send the complete menu for a restaurant. Ownly queues it, processes it asynchronously and calls your `callbackUrl` when it finishes.

POST/api/v1/menu

Ownly hosts thisEvery push replaces the existing menu. There are no partial updates.

## Request headers

Header| Description  
---|---  
`key`| Auth key  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`restaurant`| Restaurant object| Information about the restaurant, such as id and opening timings.| Required  
`categories`| Category object[]| Menu categories, each containing items or subcategories.| Required  
`variantGroups`| Variant group object[]| Sets of customisable options for menu items, such as sizes or flavours.| Required  
`variants`| Variant object[]| The individual variants associated with menu items.| Required  
`billComponents`| Bill components object| The charges and taxes referenced across the menu.| Required  
`callbackUrl`| string| Called when asynchronous processing completes. See Callback.| Required  
`timings`| Timing object[]| Timings that categories, items and the restaurant reference by id.| Optional  
`orderBillComponents`| Order bill components object| Charge ids applicable on the order. Taxes are not applied directly on the order.| Optional  
`addOnGroups`| Add-on group object[]| Groups of add-ons, such as extra toppings or sides, that customers can select when customising items.| Optional  
`meta`| Meta object| Optional metadata for the unified menu payload.| Optional  
  
## Objects

### Restaurant

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| Id of the restaurant.| Required  
`minPrepTime`| int| Minimum prep time of the restaurant.| Optional  
`timings`| string| Id of the timing.| Optional  
  
### Category

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the category.| Required  
`name`| string| The name of the category, for example "South Indian Meals", "Beverages" or "Soups".| Required  
`description`| string| A brief description of the category.| Optional  
`imageUrl`| string| The URL of an image representing the category.| Optional  
`sortOrder`| integer| The order in which categories appear.| Required  
`items`| Item object[]| The menu items under the category. Required when there are no subcategories.| Conditional  
`subcategories`| Category object[]| Subcategories such as "Hot Beverages" and "Cold Beverages" under "Beverages". Required when there are no items.| Conditional  
`timings`| string| Category availability timing id. If left blank, the category is enabled all day, all week.| Optional  
  
**Items or subcategories, never both.** A category holds either `items` or `subcategories`. They must not coexist under the same category.

### Item

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the menu item.| Required  
`name`| string| The name of the menu item, like "Margherita Pizza".| Required  
`description`| string| A detailed description of the item.| Optional  
`imageUrl`| string| A link to an image of the item.| Required  
`price`| float| The base price of the item, such as 200.50 rupees for a Margherita Pizza.| Required  
`markupPrice`| float| An optional higher price to strike off.| Optional  
`inStock`| boolean| Whether the item is available. `true` means in stock.| Required  
`recommended`| boolean| Whether the item is recommended, for example the restaurant's signature dish.| Optional  
`isFavorite`| boolean| Whether the item is marked as a favourite by customers.| Optional  
`foodType`| string| One of `veg`, `non veg`, `egg`, `vegan`, `not Specified`. Values are case-sensitive.| Required  
`tags`| string[]| Keywords associated with the item, like "Spicy" or "Gluten-Free".| Optional  
`variantGroupIds`| string[]| Ids linking the item to variant groups. For example, a pizza linked to a "Size" group.| Optional  
`addOnGroupIds`| string[]| Ids linking the item to add-on groups, such as "Extra Cheese" or "Dips".| Optional  
`nutritionalInfo`| Nutritional info object| Detailed nutrition details.| Optional  
`billComponents`| Item bill components object| Item-specific billing components, such as a "Packing Charge" and taxes.| Required  
`fulfillmentModes`| string[]| Supported modes. Currently `delivery`.| Required  
`sortOrder`| integer| The display order. 1 is shown at the top of the category.| Required  
`categoryId`| string| Id of the parent category.| Required  
`subcategoryId`| string| Id of the parent subcategory.| Optional  
`ignoreOn`| Ignore on object| What to ignore for the item while billing, for example tax.| Optional  
`gstType`| string| Whether the item carries the `goods` tax type (restaurant liable) or the `services` tax type (Ownly liable).| Optional  
`timings`| string| Item availability timing id. If left blank, the item is enabled all day, all week.| Optional  
  
### Variant group

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the variant group.| Required  
`name`| string| The name of the group, such as "Size" or "Crust Type".| Required  
`variantIds`| string[]| Ids linking the group to its variants. A "Size" group may reference "Small", "Medium" and "Large".| Required  
`sortOrder`| integer| The display order of the group among an item's customisation options.| Required  
  
### Variant

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the variant.| Required  
`name`| string| The name of the variant, such as "Large", "Thin Crust" or "Extra Spicy".| Required  
`price`| float| The price of the variant. For instance, 550.25 rupees for a large pizza.| Required  
`markupPrice`| float| An optional higher price for premium variants.| Optional  
`inStock`| boolean| Whether the variant is available.| Required  
`foodType`| string| One of `veg`, `non veg`, `egg`, `vegan`, `not Specified`. Values are case-sensitive.| Required  
`addOnGroupIds`| string[]| Links the variant to add-on groups. For example, a "Dips" group for pizza variants.| Optional  
`nutritionalInfo`| Nutritional info object| Nutritional details for the variant.| Optional  
`fulfillmentModes`| string[]| Supported modes. Currently `delivery`.| Required  
`variantGroupIds`| string[]| Links the variant to its parent group. For example, "Large" belongs to the "Size" group.| Required  
`billComponents`| Item bill components object| Billing components for the variant, such as packing charges.| Optional  
`sortOrder`| integer| The display order.| Required  
  
### Add-on group

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the add-on group.| Required  
`name`| string| The name of the group, such as "Dips", "Extra Toppings" or "Drinks".| Required  
`minimumNeeded`| integer| The minimum number of selections required. A "Toppings" group might require at least 1.| Required  
`maximumAllowed`| integer| The maximum number of selections allowed. A "Dips" group might allow up to 3.| Required  
`addOns`| Add-on object[]| The available add-ons, such as "Mushrooms", "Olives" and "Jalapeños".| Required  
`sortOrder`| integer| The display order.| Required  
  
### Add-on

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the add-on.| Required  
`name`| string| The name of the add-on, such as "Extra Cheese", "BBQ Sauce" or "Garlic Bread".| Required  
`price`| float| The price of the add-on. For example, 20 rupees for "Extra Cheese".| Required  
`inStock`| boolean| Whether the add-on is available.| Required  
`foodType`| string| One of `veg`, `non veg`, `egg`, `vegan`, `not Specified`. Values are case-sensitive. A bacon add-on would be `non veg`.| Required  
`nutritionalInfo`| Nutritional info object| Detailed nutritional information.| Optional  
`fulfillmentModes`| string[]| How the add-on can be ordered.| Required  
`sortOrder`| integer| The display order.| Required  
`imageUrl`| string| Image URL.| Optional  
  
### Item bill components

Parameter| Type| Description| Required  
---|---|---|---  
`charges`| string[]| Charge identifiers applicable to the item.| Required  
`taxIds`| string[]| Tax identifiers.| Required  
  
### Nutritional info

Nutrient fields take a Nutritional value object. The samples send `value` and `unit`.

Parameter| Type| Description| Required  
---|---|---|---  
`carbohydrate`| Nutritional value object| The carbohydrate content, for example 30g in a serving of pasta.| Optional  
`fiber`| Nutritional value object| The dietary fibre content, for example 5g in a salad bowl.| Optional  
`protein`| Nutritional value object| The protein content, for example 20g in a chicken breast.| Optional  
`calorie`| Nutritional value object| The total caloric value, for example 400 kcal for a slice of pizza.| Optional  
`sodium`| Nutritional value object| The sodium content, for example 200mg in a bowl of soup.| Optional  
`cholesterol`| Nutritional value object| The cholesterol content, for example 50mg in a cheese sandwich.| Optional  
`foodAmount`| Nutritional value object| The amount of food. Provide it in g, kg, ml or l.| Optional  
`minerals`| Nutritional value object| Mineral content, like 50mg of calcium or 20mg of iron.| Optional  
`totalSugar`| Nutritional value object| The total sugar content, such as 10g in a cookie.| Optional  
`addedSugar`| Nutritional value object| The sugar added during preparation, for instance 5g in a soft drink.| Optional  
`totalFat`| Nutritional value object| The total fat content, such as 15g in a burger.| Optional  
`saturatedFat`| Nutritional value object| The saturated fat content, for instance 5g in a croissant.| Optional  
`transFat`| Nutritional value object| The trans fat content, for example 1g in deep-fried snacks.| Optional  
`vitamins`| Nutritional value object| Vitamin content, like Vitamin C (20mg) or Vitamin D (5mg).| Optional  
`servingInfo`| string| Additional serving information, such as "1 cup" or "2 pieces".| Optional  
`additiveMap`| object| Details about additives, such as "Contains artificial sweeteners".| Optional  
`allergens`| Allergen info object| Information about allergens, for example "Contains peanuts".| Optional  
`additionalInfo`| Additional info object| Any other relevant details, like "Gluten-free" or "Low sodium".| Optional  
`salt`| Nutritional value object| The salt content, for instance 1.5g in chips.| Optional  
  
### Nutritional value

Parameter| Type| Description| Required  
---|---|---|---  
`value`| float| The numerical value of the nutrient. For instance, 200 for calories.| Optional  
`unit`| string| The unit of measurement, such as g, mg or kcal.| Optional  
`name`| string| The name of the nutrient, such as "Protein" or "Vitamin A".| Optional  
  
### Allergen info

Parameter| Type| Description| Required  
---|---|---|---  
`allergen`| string| The name of the allergen, for example "Peanuts", "Gluten" or "Dairy".| Optional  
`allergenDesc`| string| A description, for instance "Contains peanuts as an ingredient in the sauce".| Optional  
  
### Additional info

Parameter| Type| Description| Required  
---|---|---|---  
`info`| string| Any additional information, for example "This dish is part of the Keto diet".| Optional  
`remark`| string| Remarks or warnings, for instance "Spicy level: High".| Optional  
  
### Bill components

Parameter| Type| Description| Required  
---|---|---|---  
`charges`| Charge object[]| Additional charges, such as "Packaging Fee (35 rupees)".| Required  
`taxes`| Tax object[]| A list of taxes.| Required  
  
### Order bill components

Parameter| Type| Description| Required  
---|---|---|---  
`charges`| string[]| Charge identifiers.| Required  
  
### Charge

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the charge.| Required  
`name`| string| The name of the charge, such as "Delivery Fee" or "Convenience Charge".| Required  
`description`| string| Additional details about the charge.| Optional  
`value`| float| The value of the charge.| Required  
`type`| string| The type of charge: `FIXED` (for example 20 rupees per order) or `PERCENTAGE` (for example 5% of the order total). `FIXED_PER_CART`, `FIXED_PER_QUANTITY`, `PERCENTAGE_PER_CART` and `PERCENTAGE_PER_QUANTITY` are also accepted.| Optional  
`fulfillmentModes`| string[]| Where the charge applies. Currently `delivery`.| Required  
`taxes`| string[]| Applicable tax ids. For example, a "Service Charge" might have "TAX002" applied.| Required  
  
### Tax

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the tax.| Required  
`name`| string| The name of the tax, such as "CGST" or "SGST".| Optional  
`description`| string| Additional details about the tax. For example, "Applies to all food items".| Required  
`value`| float| The tax rate. For instance, 2.5% for CGST.| Required  
`fulfillmentModes`| string[]| Where the tax is applicable.| Required  
  
### Timing

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| A unique identifier for the timing.| Required  
`days`| Day object[]| Day-wise availability. For example, "Breakfast: Mon-Fri" and "Dinner: Sat-Sun".| Required  
  
### Day

Parameter| Type| Description| Required  
---|---|---|---  
`day`| string| The day of the week, for instance "Monday" or "Tuesday".| Required  
`slots`| Slot object[]| Time slots for the day. For example, breakfast on Monday might be 08:00 to 11:00.| Required  
  
### Slot

Parameter| Type| Description| Required  
---|---|---|---  
`startTime`| string| Start of the slot in `HH:MM`, 24-hour. For example "09:00".| Required  
`endTime`| string| End of the slot in `HH:MM`, 24-hour. For example "11:30".| Required  
  
### Ignore on

Parameter| Type| Description| Required  
---|---|---|---  
`tax`| bool| Whether to consider tax on the item for billing. If `true`, no tax is added for the item.| Optional  
`discounts`| bool| Whether the item is excluded from discounts. If `true`, a premium dish marked "Chef's Special" receives no discounts, even during promotions.| Optional  
  
### Meta

Parameter| Type| Description| Required  
---|---|---|---  
`rxLocation`| RxLocation object| Optional restaurant location coordinates.| Optional  
  
### RxLocation

Parameter| Type| Description| Required  
---|---|---|---  
`latitude`| string| Latitude coordinate.| Optional  
`longitude`| string| Longitude coordinate.| Optional  
  
## Callback

Menu processing is queued and handled asynchronously. Each request is tracked by a unique request id. When Ownly finishes, it calls the `callbackUrl` from your payload, for example `https://<external-host>/callback/<req_id>`, with the completion status and the results for that `requestId`.

### Callback request body

Parameter| Type| Description| Required  
---|---|---|---  
`requestId`| string| Request id of the queued menu processing.| Required  
`success`| bool| Status of the request.| Required  
`errorMsgs`| string[]| Generic error messages.| Optional  
`data`| Error object[]| Resources that failed, with the type of error, the id of the catalogue entity and the reason.| Optional  
  
### Error

Parameter| Type| Description| Required  
---|---|---|---  
`resourceId`| string| Id of the resource that failed.| Required  
`type`| string| Resource type. One of `category`, `subcategory`, `item`, `variantGroup`, `addonGroup`, `variant`, `addon`, `tax`, `charge`.| Required  
`reason`| string| The reason it failed.| Required  
  
Callback on success
    
    
    {
        "requestId": "c746a5cbeae74287b5b959b68a5f4d5d",
        "success": true
    }

Callback on failure
    
    
        "requestId": "c746a5cbeae74287b5b959b68a5f4d5d",
        "success": false,
        "data": [
            {
                "type": "item",
                "resourceId": "7011688",
                "reason": "item price cannot be negative"
            },
            {
                "type": "tax",
                "resourceId": "12764",
                "reason": "tax value cannot be negative"
            }
        ]
    }

## Sample request

The full sample, as Ownly accepts it. Scroll inside the block to read it all.

Request
    
    
    POST /api/v1/menu
    key: <your-auth-key>
    
    {
        "restaurant": {
            "id": "53349"
        },
        "categories": [
            {
                "id": "139714",
                "name": "Best in Pizza",
                "description": "Best in Pizza",
                "imageUrl": "http://image.jpg",
                "sortOrder": 7,
                "items": [],
                "subcategories": [
                    {
                        "id": "139716",
                        "name": "New Pizza",
                        "description": "New Pizzas everyday",
                        "imageUrl": "http://image.jpg",
                        "sortOrder": 1,
                        "items": [
                            {
                                "id": "701172",
                                "name": "Paneer Pizza",
                                "description": "spicy panner pizza",
                                "imageUrl": "http://img.jpg",
                                "price": 139,
                                "markupPrice": 199.9,
                                "inStock": true,
                                "recommended": false,
                                "foodType": "non veg",
                                "tags": [
                                    "spicy"
                                ],
                                "variantGroupIds": [
                                    "440072"
                                ],
                                "addonGroupIds": [
                                    "440084"
                                ],
                                "nutritionalInfo": {
                                    "carbohydrate": {
                                        "unit": "mg/g",
                                        "value": 1.1
                                    },
                                    "fiber": {
                                        "unit": "mg",
                                        "value": 60.0
                                    },
                                    "fat": {
                                        "unit": "mg",
                                        "value": 30.0
                                    },
                                    "protein": {
                                        "unit": "mg",
                                        "value": 10.0
                                    },
                                    "calorie": {
                                        "unit": "kcal",
                                        "value": 1.1
                                    }
                                },
                                "billComponents": {
                                    "charges": [
                                        "7795"
                                    ],
                                    "taxIds": [
                                        "12761",
                                        "12762",
                                        "12814",
                                        "12815"
                                    ]
                                },
                                "fulfillmentModes": [
                                    "delivery"
                                ],
                                "sortOrder": 5,
                                "categoryId": "139714",
                                "subcategoryId": "139716",
                                "ignoreOn": {
                                    "tax": false
                                }
                            }
                        ]
                    }
                ],
                "timings": "58681"
            },
            {
                "id": "134715",
                "name": "All New",
                "imageUrl": "http://image.jpg",
                "sortOrder": 1,
                "items": [
                    {
                        "id": "7021727",
                        "name": "Chicke  tikka",
                        "description": "Delicious chicken tikka",
                        "imageUrl": "http://image.jpg",
                        "price": 139,
                        "inStock": true,
                        "recommended": false,
                        "foodType": "non veg",
                        "tags": [
                            "info-services"
                        ],
                        "variantGroupIds": [],
                        "addonGroupIds": [],
                        "nutritionalInfo": {},
                        "billComponents": {
                            "charges": [
                                "7795"
                            ],
                            "taxIds": [
                                "12761",
                                "12762",
                                "12814",
                                "12815"
                            ]
                        },
                        "fulfillmentModes": [
                            "delivery"
                        ],
                        "sortOrder": 35,
                        "categoryId": "134715",
                        "subcategoryId": "132716"
                    }
                ]
            }
        ],
        "timings": [
            {
                "id": "58681",
                "days": [
                    {
                        "day": "Monday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Tuesday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Wednesday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Thursday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Friday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Saturday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Sunday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    }
                ]
            },
            {
                "id": "58719",
                "days": [
                    {
                        "day": "Wednesday",
                        "slots": [
                            {
                                "startTime": "11:30",
                                "endTime": "16:00"
                            }
                        ]
                    }
                ]
            }
        ],
        "orderBillComponents": {
            "charges": [
                {
                    "id": "7796",
                    "name": "Order level Charge",
                    "description": "",
                    "value": 30,
                    "type": "FIXED",
                    "taxes": [
                        "12763"
                    ]
                }
            ]
        },
        "addonGroups": [
            {
                "id": "440084",
                "name": "Amazing Desserts",
                "minimumNeeded": 0,
                "maximumAllowed": 10,
                "sortOrder": 3,
                "addOns": [
                    {
                        "id": "1595275",
                        "name": "Chocolate",
                        "price": 139,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 1,
                        "imageUrl": "http://image.jpg"
                    },
                    {
                        "id": "1295275",
                        "name": "Chicken Sausage",
                        "price": 39,
                        "inStock": true,
                        "foodType": "non veg",
                        "nutritionalInfo": {},
                        "sortOrder": 2,
                        "imageUrl": "http://image.jpg"
                    }
                ]
            },
            {
                "id": "450102",
                "name": "Toppings",
                "minimumNeeded": 0,
                "maximumAllowed": 1,
                "sortOrder": 1,
                "addOns": [
                    {
                        "id": "1535340",
                        "name": "Chicken ",
                        "price": 0,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 146,
                        "imageUrl": ""
                    }
                ]
            },
            {
                "id": "460102",
                "name": "Choose One Cheese Burst Flavor (r)",
                "minimumNeeded": 0,
                "maximumAllowed": 1,
                "sortOrder": 1,
                "addOns": [
                    {
                        "id": "1565340",
                        "name": "Cheesy Cheese Burst",
                        "price": 0,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 246,
                        "imageUrl": ""
                    }
                ]
            }
        ],
        "variantGroups": [
            {
                "id": "440072",
                "name": "Base",
                "variantIds": [
                    "1595518",
                    "1695518"
                ],
                "sortOrder": 1
            },
            {
                "id": "470072",
                "name": "Size",
                "variantIds": [
                    "1395518",
                    "1495518"
                ],
                "sortOrder": 0
            },
            {
                "id": "570072",
                "name": "Size",
                "variantIds": [
                    "2495518"
                ],
                "sortOrder": 0
            }
        ],
        "variants": [
            {
                "id": "1595518",
                "name": "crust",
                "price": 429,
                "inStock": true,
                "foodType": "veg",
                "variantGroupIds": [
                    "470072"
                ],
                "addonGroupIds": [],
                "billComponents": {
                    "charges": ["779123"]
                },
                "sortOrder": 0
            },
            {
                "id": "1395518",
                "name": "Regular",
                "price": 429,
                "inStock": true,
                "foodType": "veg",
                "addonGroupIds": [
                    "460102"
                ],
                "sortOrder": 0
            },
            {
                "id": "1495518",
                "name": "Large",
                "price": 529,
                "inStock": true,
                "foodType": "veg",
                "sortOrder": 1,
                "addonGroupIds": [
                    "450102"
                ]
            },
            {
                "id": "1695518",
                "name": "pan",
                "price": 129,
                "inStock": true,
                "foodType": "veg",
                "nutritionalInfo": {},
                "variantGroupIds": [
                    "570072"
                ],
                "sortOrder": 1,
                "addonGroupIds": null
            },
            {
                "id": "2495518",
                "name": "Large",
                "price": 729,
                "inStock": true,
                "foodType": "veg",
                "addonGroupIds": null,
                "sortOrder": 0
            }
        ],
        "billComponents": {
            "charges": [
                {
                    "id": "7795",
                    "name": "Packing Charge",
                    "description": "",
                    "value": 20,
                    "type": "FIXED",
                    "fulfillmentModes": [
                        "delivery"
                    ],
                    "taxes": [
                        "12764"
                    ]
                },
                {
                    "id": "7796",
                    "name": "Handling Charge",
                    "description": "",
                    "value": 30,
                    "type": "FIXED",
                    "fulfillmentModes": null,
                    "taxes": [
                        "12763"
                    ]
                }
            ],
            "taxes": [
                {
                    "id": "12761",
                    "name": "CGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12762",
                    "name": "SGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12763",
                    "name": "Delivery Charge Tax",
                    "description": "",
                    "value": 18,
                    "fulfillmentModes": null
                },
                {
                    "id": "12764",
                    "name": "Packing Charge",
                    "description": "",
                    "value": 5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12814",
                    "name": "SGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12815",
                    "name": "CGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                }
            ]
        },
        "callbackUrl": "https://host.com/request-id",
        "meta": {
            "rxLocation": {
                "latitude": "12.9716",
                "longitude": "77.5946"
            }
        }
    }

## Responses

200 Success
    
    
    {
        "message": "Menu processed successfully"
    }

400 Error
    
    
    {
        "error": "error message"
    }

**Synchronous and asynchronous processing.**

  * Whether your integration processes menus synchronously or asynchronously is set up by Ownly. `callbackUrl` is required only for asynchronous integrations; without it the request fails with `400` and `"Callback URL is required for async processing"`.
  * For asynchronous integrations a `200` response with `"Menu request is queued for processing"` only means the request was accepted. The result is sent later to `callbackUrl`. Make the last path segment of `callbackUrl` the request id, because Ownly sends that segment back as `requestId`.
  * Synchronous integrations receive validation failures in the `400` response, in an `error` object that lists the failing fields.
  * The callback is sent once and is not retried. If you did not receive it, push the menu again.
  * The restaurant must already be mapped to your store id by Ownly. Otherwise the push fails with `400` and `"Store not found"`. Contact Ownly to have the store mapped.



**Validation limits.**

  * `name` must not be empty or longer than 100 characters. `description` must not be longer than 2000 characters.
  * `foodType` is case-sensitive. Use exactly `veg`, `non veg`, `egg`, `vegan` or `not Specified`.
  * Charge `type` accepts `FIXED`, `PERCENTAGE`, `FIXED_PER_CART`, `FIXED_PER_QUANTITY`, `PERCENTAGE_PER_CART` and `PERCENTAGE_PER_QUANTITY`.
  * Prices, taxes and charges must not be negative. Prices are truncated to two decimals.
  * A `markupPrice` equal to `price` is ignored.
  * Items with `ignoreOn.tax` set are treated as tax-inclusive: Ownly derives the pre-tax price by dividing the price by one plus the item's tax rates.

## Inventory update
Update the stock status of items, variants and add-ons in Ownly. Use it to mark things out of stock, and to say when they return.

POST/api/v1/item-status

Ownly hosts thisOne call applies the same `inStock` value to every item, variant and add-on you list.

## Request headers

Header| Description  
---|---  
`Authorization`| Your auth key, as issued by Ownly for this call.  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`restId`| string| The unique identifier for the restaurant.| Required  
`items`| string[]| Menu item identifiers whose stock status is changing.| Required  
`variants`| string[]| Variant identifiers whose stock status needs an update.| Required  
`addOns`| string[]| Add-on identifiers whose stock status needs an update.| Required  
`inStock`| boolean| The availability status. `true` means available, `false` means out of stock. Applies to all specified items, variants and add-ons.| Required  
`nextAvailableAt`| integer| Unix timestamp in milliseconds (13 digits) for when the out-of-stock items will be restocked.  
**Note:** Ownly restocks automatically at this time only for some integrations. Manage stock restoration directly from your side by sending `inStock: true`.| Optional  
  
## Sample request

Request
    
    
    POST /api/v1/item-status
    Authorization: Basic <credentials>
    
    {
        "restId": "53349",
        "addOns": [
            "1595275"
        ],
        "inStock": false,
        "items": [
            "701172"
        ],
        "variants": [
            "1595518"
        ],
        "nextAvailableAt": 1717209600000
    }

## Responses

200 Success
    
    
    {
        "message": "All inventory updates processed successfully"
    }

400 Error
    
    
    {
        "error": "error message"
    }

**Partial success.** If some updates in the request succeed and others fail, Ownly returns `207` with a message such as `"Partial success: 1/2 updates succeeded"`. The response does not say which updates failed; send the request again, and contact Ownly if the failure repeats.

**Store mapping.** The restaurant must already be mapped to your `restId` by Ownly. Otherwise the call fails with `400` and `"Restaurant Menu not found"`.

## Order relay
Ownly relays every new order to your system. Expose this endpoint and Ownly will call it each time a customer places an order.

POST/api/v1/order/

Your POS hosts thisOwnly calls your host with the full order.

**Respond with a 2xx status straight away.** If your endpoint returns an error or times out, the order is treated as not delivered to your system. Ownly may send the same order again, so handle a repeated `orderId` without creating a duplicate. Accept or reject the order afterwards with the order status call.

## Request headers

Header| Description  
---|---  
`key`| Key  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`orderInfo`| Order info object| The key details about the order itself: order id, restaurant id, order type, discounts, and charges like subtotal, taxes and total. It also carries payment mode, preparation time and delivery mode.| Required  
`payment`| Payment object| The payment details: the method (for example cash, card or UPI), the status (paid or unpaid) and the amounts.| Required  
`customer`| Customer object| Details about the customer placing the order: the customer's name and, for some integrations, a masked phone number.| Required  
`items`| Item object[]| The individual menu items in the order, including item id, name, quantity, price and associated charges or instructions.| Required  
`otp`| OTP object| One-time password for pickup verification. Sent only for some integrations.| Optional  
`prepTimeDetails`| Prep time details object| **Not yet available.** Ownly does not send this object today; keep using your existing preparation time workflow. Planned: predicted kitchen preparation time and the allowed adjustment thresholds.| Optional  
  
## Objects

### Order info

Parameter| Type| Description| Required  
---|---|---|---  
`orderId`| string| The Ownly order number. Send this same value as `orderId` in every order status call.| Required  
`restId`| string| The unique identifier for the restaurant.| Required  
`instruction`| string| Special instructions from the customer, for example "Please make it extra spicy".| Optional  
`status`| string| The current status of the order. Always `placed` here.| Required  
`subTotal`| float| The total price of the items excluding taxes and charges. When items have `itemDiscounts`, it is the total at listed prices, before item discounts.| Required  
`totalPackingCharge`| float| Total charge for packing collected.| Optional  
`totalTaxes`| float| The total tax amount.| Required  
`createdAt`| int| The Unix timestamp when the order was placed.| Required  
`total`| float| The total amount: `total = subtotal + charges + taxes`.| Required  
`deliveryMode`| string| The mode of delivery. One of `self_delivery`, `delivery`. `delivery` unless Ownly has set your integration up for self delivery.| Optional  
`discounts`| Discount object[]| Order-level discounts applied to the order. Omitted when none exist.| Optional  
  
### Discount

Parameter| Type| Description| Required  
---|---|---|---  
`scope`| string| Where the discount applies. `CART` applies to the entire cart and order total. `ITEM` is reserved: item-level discounts are not sent here, they are sent in `items[].itemDiscounts`. Only restaurant-funded cart discounts appear here.| Required  
`value`| float| The discount value. Its meaning depends on `type`.| Required  
`type`| string| How `value` is read. `PERCENTAGE`: value is the percentage (10 means 10% off). `FIXED`: value is the amount in currency units (50.9 means ₹50.90 off).| Required  
  
### Payment

Parameter| Type| Description| Required  
---|---|---|---  
`mode`| string| The mode of payment used. For example, "online".| Required  
`status`| string| The current payment status. Possible value: `paid`.| Required  
`amountPaid`| float| **Currently always`0`.** Do not use it for reconciliation; use `orderInfo.total` instead. Planned: the amount paid by the customer, for example 500.00 rupees.| Required  
  
### Customer

Parameter| Type| Description| Required  
---|---|---|---  
`firstName`| string| The customer's name as entered on the order. For example, "John Doe". Ownly does not split the name into first and last parts for most integrations.| Required  
`lastName`| string| Usually empty. Only a few integrations receive the last name separately; do not depend on it.| Optional  
`phoneNumber`| string| Customer phone, as a masked number, for integrations enabled for masked numbers. Empty for other integrations; those integrations call the Call masking API to reach the customer. Integrations where the restaurant delivers the order may receive the real number.| Optional  
  
### OTP

Parameter| Type| Description| Required  
---|---|---|---  
`pickup`| integer| OTP for pickup verification.| Optional  
`drop`| integer| **Not yet available.** Ownly does not send the drop OTP to your system today. Planned: OTP for drop-off verification.| Optional  
  
### Prep time details (not yet available)

Parameter| Type| Description| Required  
---|---|---|---  
`predictedPrepTime`| integer| Initial kitchen preparation time in minutes. For example, 15.| Optional  
`maxIncreaseThreshold`| integer| Maximum minutes the restaurant may increase `predictedPrepTime`. Allowed maximum is `predictedPrepTime + maxIncreaseThreshold` (15 + 3 = 18).| Optional  
`maxDecreaseThreshold`| integer| Maximum minutes the restaurant may decrease `predictedPrepTime`. Allowed minimum is `predictedPrepTime − maxDecreaseThreshold` (15 − 5 = 10).| Optional  
  
If `prepTimeDetails` is omitted, continue with the existing preparation time workflow.

### Item

Parameter| Type| Description| Required  
---|---|---|---  
`itemId`| string| The unique identifier for the item.| Required  
`name`| string| The name of the item. For example, "Chicken Biryani".| Required  
`quantity`| integer| The quantity of the item. For example, 2.| Required  
`unitPrice`| float| The price per unit, for example 250.00 rupees. This is the listed price, before any discount. When the item has `itemDiscounts`, the discount is not applied to `unitPrice`; it is given separately in `itemDiscounts`.| Required  
`taxes`| Taxes object[]| The tax details for the item.| Required  
`charges`| Charges object[]| Additional charges applicable for the item.| Required  
`instruction`| string| Special instructions for the item. For example, "Extra Spicy".| Optional  
`variants`| Variants object[]| The variant details for the item, for example size or type.| Conditional  
`addOns`| Add-on object[]| Add-ons associated with the item.| Conditional  
`itemDiscounts`| Item discount object[]| Discounts applied to this item and its variants. Omitted when the item has no discount. At most one entry per item. Not repeated in `orderInfo.discounts`.| Optional  
  
### Item discount

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| The unique identifier of the offer that produced the discount.| Required  
`title`| string| The display name of the offer. For example, "First Off".| Required  
`mode`| string| How the offer is configured: `PERCENTAGE` or `FIXED`. Informational only; use `amount` for the discount value.| Required  
`value`| float| The configured discount: a percentage when `mode` is `PERCENTAGE` (20 means 20% off), or an amount in currency units when `FIXED`. Informational only.| Required  
`amount`| float| Total discount for the whole line, in currency units: the item plus all its discounted variants, multiplied by quantity. Equals `itemAmount + variantAmount`. This is the amount to subtract from the item `subTotal`.| Required  
`itemAmount`| float| The part of `amount` that comes from the base item, multiplied by quantity.| Required  
`variantAmount`| float| The part of `amount` that comes from the item's variants, including nested variants, multiplied by quantity. 0 when no variant is discounted.| Required  
  
**How item discounts add up**

  * For an item with `itemDiscounts`, `unitPrice` (item and variants) and the item `subTotal` are the listed prices before the discount. The amount charged for the line is `subTotal − amount`.
  * The item total is `subTotal − amount + item taxes`. Taxes are calculated on the discounted amount.
  * `orderInfo.subTotal` is the sum of the item `subTotal` values, before item discounts. `orderInfo.total` is the amount payable: `total = subTotal − item discounts − order-level (CART) discounts + taxes + charges`.
  * Discounted variants carry their own `discountAmount`. Add-ons are not discounted.
  * Item-level discounts are never aggregated into `orderInfo.discounts`, which only carries order-level (`CART`) discounts.
  * Items without a discount are unchanged: no `itemDiscounts`, and the prices are the charged prices.
  * Example: quantity 2, item `unitPrice` 312.5 with one variant at 125, and a 20% offer. The item `subTotal` is 875 and `amount` is 175 (`itemAmount` 125 + `variantAmount` 50), so the line is charged at 700 before taxes and charges.



### Variants

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| The unique identifier for the variant.| Required  
`name`| string| The name of the variant. For example, "Large".| Optional  
`unitPrice`| float| The price of the variant, for example 100.00 rupees. This is the listed price, before any discount.| Required  
`discountAmount`| float| The discount on this variant for the whole line: the per-unit discount × item quantity. Present only when the variant is discounted. The sum over all variants equals `variantAmount` in the Item discount object.| Optional  
`variants`| Variants object[]| Nested variant details.| Conditional  
`addOns`| Add-on object[]| Additional add-ons associated with the variant.| Conditional  
  
### Add-on

Parameter| Type| Description| Required  
---|---|---|---  
`id`| string| The unique identifier for the add-on.| Required  
`name`| string| The name of the add-on. For example, "Extra Cheese".| Required  
`unitPrice`| float| The price of the add-on. For example, 50.00 rupees.| Required  
  
### Taxes

Parameter| Type| Description| Required  
---|---|---|---  
`title`| string| The name of the tax. For example, "SGST".| Required  
`value`| float| The tax amount. For example, 25.00 rupees.| Required  
`percentage`| float| The tax percentage. For example, 2.50.| Required  
`liabilityOn`| string| Who bears the tax: `merchant` (the restaurant) or `aggregator`.| Required  
  
### Charges

Parameter| Type| Description| Required  
---|---|---|---  
`title`| string| The name of the charge. For example, "Delivery Charge".| Required  
`value`| float| The amount of the charge. For example, 30.00 rupees.| Required  
`liabilityOn`| string| Who bears the charge. Currently always `aggregator`.| Required  
  
## Sample request

Request
    
    
    POST /api/v1/order/
    key: <key>
    
    {
      "orderInfo": {
        "orderId": "ORD123456",
        "restId": "REST1001",
        "instruction": "Make it spicy",
        "status": "placed",
        "subTotal": 500.0,
        "totalPackingCharge": 20.0,
        "totalTaxes": 45.0,
        "createdAt": 1717046400,
        "total": 565.0,
        "deliveryMode": "delivery",
        "discounts": [
          {
            "scope": "CART",
            "value": 10,
            "type": "PERCENTAGE"
          }
        ]
      },
      "payment": {
        "mode": "online",
        "status": "paid",
        "amountPaid": 0
      },
      "customer": {
        "firstName": "John Doe",
        "phoneNumber": ""
      },
      "otp": {
        "pickup": 1234
      },
      "items": [
        {
          "itemId": "ITEM001",
          "name": "Chicken Biryani",
          "quantity": 2,
          "unitPrice": 250.0,
          "instruction": "Extra Spicy",
          "taxes": [
            {
              "title": "SGST",
              "value": 12.5,
              "percentage": 2.5,
              "liabilityOn": "merchant"
            },
            {
              "title": "CGST",
              "value": 12.5,
              "percentage": 2.5,
              "liabilityOn": "merchant"
            }
          ],
          "charges": [
            {
              "title": "Packing Charge",
              "value": 10.0,
              "liabilityOn": "aggregator"
            }
          ],
          "variants": [
            {
              "id": "VAR001",
              "name": "Family Pack",
              "unitPrice": 125.0,
              "variants": [],
              "addOns": [
                {
                  "id": "ADDON001",
                  "name": "Extra Raita",
                  "unitPrice": 20.0
                }
              ]
            }
          ],
          "addOns": [
            {
              "id": "ADDON002",
              "name": "Extra Salad",
              "unitPrice": 15.0
            }
          ]
        }
      ]
    }

## Responses

200 Success
    
    
    {
        "message": "Order Details successfully communicated."
    }

400 Error
    
    
    {
        "error": "error message"
    }

## Order status exchange
Both systems expose this endpoint to exchange an order's status. Your POS sends acceptance, cancellation and food ready; Ownly sends customer cancellation.

POST/api/v1/order-status

Both systems host thisRestaurant cancellation after acceptance uses this same endpoint.

## Request headers

Header| Description  
---|---  
`key`| Key  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`orderId`| string| The Ownly order id.| Required  
`restaurantId`| string| The restaurant id. Send it as `restaurantId`; a field named `restId` is ignored.| Optional  
`metadata`| object| Optional extra information. `metadata.isAutoAccepted` (boolean) tells Ownly that your system accepted the order automatically.| Optional  
`status`| string| The new status of the order. See Status values.| Required  
`reason`| string| Cancellation reason code. Send it when `status` is `RESTAURANT_CANCELLED`. See Cancellation reason.| Conditional  
`reasonDetails`| string| **Not yet available.** Ownly does not read this field today. Planned: free-text cancellation details when `reason` is `other`.| Conditional  
`finalPrepTime`| integer| **Not yet available.** Ownly does not read this field today. Planned: final kitchen preparation time in minutes, sent with `RESTAURANT_ACCEPTED`.| Optional  
  
## Status values

Value| Sent by| Meaning  
---|---|---  
`RESTAURANT_ACCEPTED`| Your POS| The restaurant accepted the order.  
`RESTAURANT_CANCELLED`| Your POS| The restaurant cancelled the order. Requires a `reason`.  
`FOOD_READY`| Your POS| The food is ready.  
`CUSTOMER_CANCELLED`| Ownly| The customer cancelled the order.  
  
## Cancellation reason

Value| Meaning  
---|---  
`item_out_of_stock`| One or more items required for the order are unavailable.  
`store_closed`| The restaurant is closed.  
`store_busy`| The restaurant cannot fulfil the order due to high load.  
`other`| The cancellation does not match any predefined reason.  
  
**Rules to follow**

  * Send a `reason` with every cancellation, using one of the values above. Ownly records the value you send and does not currently reject other values, so a misspelt reason is stored as written.
  * Send only the status values listed above. Ownly does not reject an unknown `status`; it is written onto the order as the order's status.
  * Repeating `RESTAURANT_ACCEPTED` is safe: Ownly returns the order's existing status. An order that is already completed or cancelled rejects further updates with `400` and the code `order_invalid_state`.



**Cancelling after acceptance.** `RESTAURANT_CANCELLED` after `RESTAURANT_ACCEPTED` is allowed only when all of these are true: the feature is enabled for your integration, no `FOOD_READY` has been sent for the order, and the order is in `RESTAURANT_ACCEPTED`, `RIDER_ASSIGNED` or `RIDER_AT_STORE`. Otherwise the call fails with `400`, the code `order_invalid_state` and the message "cannot be cancelled by restaurant after acceptance". Ask Ownly whether the feature is enabled for you.

## Sample requests

Restaurant accepted
    
    
    POST /api/v1/order-status
    key: <key>
    
    {
      "orderId": "1783513160580978958",
      "restaurantId": "10454115",
      "status": "RESTAURANT_ACCEPTED"
    }

Standard cancellation reason
    
    
    POST /api/v1/order-status
    key: <key>
    
    {
      "orderId": "1783513160580978958",
      "restaurantId": "10454115",
      "status": "RESTAURANT_CANCELLED",
      "reason": "item_out_of_stock"
    }

Other cancellation reason
    
    
    POST /api/v1/order-status
    key: <key>
    
    {
      "orderId": "1783513160580978958",
      "restaurantId": "10454115",
      "status": "RESTAURANT_CANCELLED",
      "reason": "other"
    }

## Responses

200 Success
    
    
    {
        "message": "Order status updated successfully"
    }

400 Error
    
    
    {
        "error": "error message"
    }

## Call masking
Retrieve a masked contact number and OTP to start a call between two entities for an order. The `from` and `to` query parameters name who is calling whom.

GET/api/v1/contact

Ownly hosts thisPass the order id and the two entities as query parameters.

## Request headers

Header| Description  
---|---  
`key`| Key  
`Accept`| `application/json`  
  
## Query parameters

Parameter| Type| Description| Required  
---|---|---|---  
`orderId`| string| Unique string identifier for the order. For example, "17277272828828".| Required  
`from`| string| Origin entity initiating the contact. Must be `restaurant`.| Required  
`to`| string| Target entity receiving the contact. Must be `customer`.| Required  
  
## Response body

Parameter| Type| Description| Required  
---|---|---|---  
`number`| string| Masked contact number for the call.| Required  
`otp`| string| 6-digit PIN for call verification.| Required  
  
## Sample request

cURL
    
    
    curl --location 'https://api.baseurl.com/api/v1/contact?orderId=172282882929&from=restaurant&to=customer' \
    --header 'Accept: application/json'

## Responses

200 Success
    
    
    {
      "number": "1234567890",
      "otp": "482901"
    }

400 Error
    
    
    {
        "error": "error message"
    }

**When the call fails.**

  * `400`: `orderId`, `from` or `to` is missing, `from` is not `restaurant`, or `to` is not `customer`. Only a restaurant calling a customer is supported.
  * `403` with `"Access denied."`: call masking through this API is not enabled for your integration. Contact Ownly to have it enabled.
  * `500` with `"Failed to fetch contact details"`: the masked number or OTP could not be created. Try again, and contact Ownly if it keeps failing.

## Rider status
Ownly tells your system where the rider is on an order, from assignment to delivery. Expose this endpoint on your own host.

POST<upstream-host>/api/v1/rider-status

Your POS hosts thisOwnly calls your host as the order moves.

## Request headers

Header| Description  
---|---  
`key`| Key  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`orderId`| string| Unique identifier for the order for which the rider status is being updated.| Required  
`status`| string| The current status of the rider for the order. See Status values.| Required  
`riderDetails`| Rider details object| The rider's name and phone number.| Required  
  
## Status values

Value| Meaning  
---|---  
`RIDER_ASSIGNED`| A rider has been assigned to the order.  
`RIDER_AT_STORE`| The rider has reached the store.  
`OUT_FOR_DELIVERY`| The rider is on the way to the customer.  
`REACHED_DROP_LOCATION`| The rider has reached the drop location.  
`DELIVERED`| The order has been delivered.  
  
### Rider details

Parameter| Type| Description| Required  
---|---|---|---  
`name`| string| The name of the assigned rider. For example, "Ram" is the delivery executive handling the order.| Required  
`phone`| string| The phone number of the rider, as held by Ownly. It is not guaranteed to be masked. For example, "9876543210".| Required  
  
## Sample request

Request
    
    
    POST <upstream-host>/api/v1/rider-status
    key: <key>
    
    {
      "orderId": "10454115",
      "status": "OUT_FOR_DELIVERY",
      "riderDetails": {
        "name": "Ram",
        "phone": "9******210"
      }
    }

## Responses

200 Success
    
    
    {
        "message": "Delivery Status updated successfully."
    }

400 Error
    
    
    {
        "error": "error message"
    }

**When rider status is not sent.** Ownly does not send rider status for orders that the restaurant delivers itself, for integrations set up for self delivery. When an order is cancelled, Ownly calls the customer-cancel endpoint configured for your integration with the status `CUSTOMER_CANCELLED`; handle that call as well.

## Store status
Enable or disable a store on Ownly. Take a restaurant offline when the kitchen is closed or overwhelmed, and bring it back when it is ready.

POST/api/v1/store-status

Ownly hosts thisThe `orderingEnabled` flag decides whether the store accepts new orders.

## Request headers

Header| Description  
---|---  
`key`| Key  
  
## Request body

Parameter| Type| Description| Required  
---|---|---|---  
`restId`| string| Unique identifier of the restaurant whose status is being updated.| Required  
`orderingEnabled`| boolean| The current status of the restaurant: whether it is accepting new orders. `true` means open for new orders.| Required  
`nextAvailableAt`| int| Unix timestamp in **milliseconds** (13 digits) for when the store should reopen. Used only when `orderingEnabled` is `false`; Ownly then re-enables the store automatically at that time.  
**Note:** A value in seconds (10 digits) is treated as a time in the past, so no automatic reopening is scheduled and the store stays closed until you send `orderingEnabled: true`.| Optional  
`reason`| string| Reason for store closure.| Optional  
  
## Sample request

Request
    
    
    POST /api/v1/store-status
    key: <key>
    
    {
        "restId": "b7hi36eg",
        "orderingEnabled": true
    }

## Responses

200 Success
    
    
    {
        "message": "success"
    }

400 Error
    
    
    {
        "error": "error message"
    }

## All endpoints
Filter by name, path or parameter. Each call is hosted by one side, except order status, which both host.

Menu management

POST/api/v1/menuPush the full menuOwnlyPOST/api/v1/item-statusUpdate stock for items, variants and add-onsOwnly

Order management

POST/api/v1/order/Receive a new order from OwnlyYour POSPOST/api/v1/order-statusExchange accepted, ready and cancelledBothGET/api/v1/contactGet a masked number and OTP for a callOwnly

Rider management

POST<upstream-host>/api/v1/rider-statusReceive rider assignment through deliveryYour POS

Store management

POST/api/v1/store-statusTurn ordering on or off for a storeOwnly

No endpoint matches that search.

## Change log
Changes to the API contract and the documentation, newest first.

30-11-2026

  * Added more context on store status: `nextAvailableAt` is a Unix timestamp in milliseconds (13 digits), and it is used to schedule the automatic reopening of the store
  * Added liability details to the order relay: tax `liabilityOn` accepts `merchant` or `aggregator`, and charges use `liabilityOn` and are currently always `aggregator`
  * Added details to the order status exchange: the restaurant id is sent as `restaurantId`, the optional `metadata.isAutoAccepted` flag is described, and the rules for cancelling after acceptance are included
  * Added menu push response details for synchronous and asynchronous integrations, the `207` partial-success response for inventory, the allowed `foodType` and charge `type` values, name and description limits, and the store-mapping error
  * Added call masking error responses (`400`, `403`, `500`) and the supported `from` and `to` values
  * Added status notes for fields that are planned but not yet sent: `prepTimeDetails`, `finalPrepTime`, `reasonDetails` and `otp.drop`. `payment.amountPaid` is currently always `0`



16-10-2026

  * Added optional `itemDiscounts` in the Item object under Order relay to carry item-level discounts
  * Added optional `discountAmount` in the Variants object under Order relay
  * For items with `itemDiscounts`, `unitPrice` (item and variants) and `subTotal` are now the listed prices before the discount, and `orderInfo.subTotal` is the sum of those listed subtotals
  * Clarified that item-level discounts are not sent in `orderInfo.discounts`



29-09-2026

  * Documented request headers (`key`) for Rider status update under Rider management



20-08-2026

  * Added `ioos` object for collecting items and `nextAvailableAt` data in the restaurant cancellation call under Order status exchange



14-08-2026

  * Added optional `prepTimeDetails` object (`predictedPrepTime`, `maxIncreaseThreshold`, `maxDecreaseThreshold`) at order root level in Order relay
  * Added optional `finalPrepTime` for `RESTAURANT_ACCEPTED` under Order status exchange



11-08-2026

  * Added optional `discounts` in the Order info object under Order relay



07-08-2026

  * Restaurant cancellation: API contract update for the `reason` enum and `reasonDetails` under Order status exchange



06-08-2026

  * Added Call masking API (`GET /api/v1/contact`) under Order management



19-05-2026

  * Added `phoneNumber` (masked) to the Customer object in Order relay
  * Added `otp` object (`pickup`, `drop`) at order root level in Order relay



17-04-2026

  * Added support for the `meta` object for storing auto-acceptance during order status exchange



13-04-2026

  * Added support for the `meta` object for storing `rxLocation` (restaurant latitude and longitude) in Menu push



12-09-2025

  * Updated the `riderDetails` object in the Rider status API



05-09-2025

  * Fixed the `items` field name in the Order relay sample request body



31-07-2025

  * Changed `riderData` to `riderDetails` in the Rider status update API



24-07-2025

  * Changed `taxes` to `taxIds` in the item bill component
  * Added `gstType` and `timings` in the item component



01-07-2025

  * Updated the enums for the rider status and order status APIs


---

# Legacy Documentation (v1)

# Ownly POS Integration Documentation

> Exported from v1 (the original exported Notion pages).

# Restaurant Menu & Order Management Integration

![](../Restaurant%20Menu%20&%20Order%20Management%20Integration%201fa2f48af06480c1abb7e6f5c820ba46/POS.png)

![](https://www.notion.so/icons/dining_green.svg)

# Restaurant Menu & Order Management Integration

There are 2 section in this document, one is the Guide section that will help you understand the functionalities and second is the API documentation that will help you understand about the API contracts.

[![](https://www.notion.so/icons/book_green.svg)Guides](../Restaurant%20Menu%20&%20Order%20Management%20Integration%201fa2f48af06480c1abb7e6f5c820ba46/Guides%201fa2f48af064812191d2e2b332e81ebf.html)

[![](https://www.notion.so/icons/swap-horizontally_green.svg)API Documentation](../Restaurant%20Menu%20&%20Order%20Management%20Integration%201fa2f48af06480c1abb7e6f5c820ba46/API%20Documentation%201fa2f48af06481b78f71f34f45c13e81.html)

---

# API Documentation

![](API%20Documentation%201fa2f48af06481b78f71f34f45c13e81/POS.png)

![](https://www.notion.so/icons/swap-horizontally_green.svg)

# API Documentation

Change Logs

16-10-2026

  * Added optional `itemDiscounts` in Item Object under Order Relay to carry item-level discounts
  * Added optional `discountAmount` in Variants Object under Order Relay
  * For items with `itemDiscounts`, `unitPrice` (item and variants) and `subTotal` are now the listed prices before the discount, and `orderInfo.subTotal` is the sum of those listed subtotals
  * Clarified that item-level discounts are not sent in `orderInfo.discounts`



29-09-2026

  * Documented request headers (`key`) for Rider Status Update under Rider Management



20-08-2026

  * Added `ioos` object for collecting `items` and `nextAvailableAt` data in Restaurant Cancellation call under Order Status Exchange.



14-08-2026

  * Added optional `prepTimeDetails` object (`predictedPrepTime`, `maxIncreaseThreshold`, `maxDecreaseThreshold`) at order root level in Order Relay
  * Added optional `finalPrepTime` for `RESTAURANT_ACCEPTED` under Order Status Exchange



11-08-2026

  * Added optional `discounts` in Order Info Object under Order Relay



07-08-2026

  * Restaurant Cancellation — API contract update for `reason` enum and `reasonDetails` under Order Status Exchange



06-08-2026

  * Added Call Masking API (`GET /api/v1/contact`) under Order Management



19-05-2026

  * Added `phoneNumber` (masked) to Customer object in Order Relay
  * Added `otp` object (`pickup`, `drop`) at order root level in Order Relay



17-04-2026

  * Added support for meta object for storing autoacceptance during order status exchange



13-04-2026

  * Added support for meta object for storing rxLocation (restaurant lat/long coordinates) in Menu Push



12-09-2025

  * Updated “riderDetails” object in Rider Status API 



05-09-2025

  * Fixed “items” field name in Order Relay Sample Request Body



31-07-2025

  * Changed riderData to riderDetails in Rider Status Update API



24-07-2025

  * Changed taxes to taxIds in item bill component


  * Added gstType and timings in item component



01-07-2025

  * Updated ENUMs for rider status and order status API



# Introduction

* * *

The Ownly API is organised around REST framework. A REST API (also known as RESTful API) is an application programming interface (API or web API) that conforms to the constraints of REST architectural style and allows for interaction with RESTful web services.

# Endpoints

* * *

Menu Management

* * *

Menu Integration

* * *

API to push the menu to Ownly systems

**Request URL**

**POST****/** api/v1/menu

**Request Headers**

* * *

Header| Description  
---|---  
key| Auth Key  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`restaurant`| Restaurant Object| Information about the restaurant, such as id, opening timings.| Yes  
`categories`| Category Object| A collection of menu categories, each containing detailed information about menu items and subcategories| Yes  
`timings`| Timing Object| List of timings applicable at either category, restaurant|   
`orderBillComponents`| Order Bill Components| Contains a list of charge ids applicable on order. Taxes won't be applied directly on the order|   
`addOnGroups`| Add On Group Object| A list of add-on groups, each containing options like extra toppings or sides that customers can select when customising menu items.|   
`variantGroups`| Variant Group Object| A list of variant groups, each representing a set of customisable options (e.g., sizes or flavours) for menu items.| Yes  
`variants`| Variant Object| A detailed list of individual variants associated with menu items.| Yes  
`billComponents`| Bill Components Object| Contains a list of charges and taxes| Yes  
`callbackUrl`| string  
  
| Each Menu Sync request includes a callbackUrl in the payload, along with a unique request_id that identifies the queued menu processing task. Once Ownly completes the asynchronous processing of the menu request, a callback is triggered to the provided callbackUrl. This callback notifies the requester of the completion status and any relevant results associated with the original request_id.  
  
  
Example: https://<external-host>/callback/<req_id>  
Data sent:   
**Callback URL Request body**|  Yes  
`meta`| Meta Object| Optional metadata for the unified menu payload.|   
  
**Restaurant Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| id of the restaurant| Yes  
`minPrepTime`| int| minimum prep time of the restaurant| No  
`timings`| string| id of the timing| No  
  
**Category Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the category.| Yes  
`name` | string| The name of the Category.  
Ex: “South Indian Meals”, “Beverages” or “Soups” | Yes  
`description`| string| A brief description of the Category. For example, "A selection of cold and hot drinks, including coffee and tea.”  
|   
`imageUrl`| string| The URL of an image representing the category.| No  
`sortOrder`| integer| The order in which categories appear.  
| Yes  
`items`| array[Item]| A list of menu items under the category. For example, the **"Beverages"** category could include items like "Latte" or "Iced Tea."| **Yes** if there are no subcategories  
**No** if there are subcategories  
**NOTE** : Items and subcategories should not coexit under a same category  
`subcategories`| array[Category]| A list of subcategories, such as “Hot Beverages” and “Cold Beverages” under the “Beverages” category.| **Yes** if there are no items  
**No** if there are items  
**NOTE** : Items and subcategories should not coexit under a same category  
`timings`| string| Category availability timing id.| No  
**NOTE** : If left blank, it is assumed to be enabled all day/week  
  
**Item Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the menu item.| Yes  
`name`| string| The name of the menu item, like “Margherita Pizza”| Yes  
`description`| string| A detailed description of the item, such as "Classic pizza topped with fresh mozzarella, tomatoes, and basil.”|   
`imageUrl`| string| A link to an image of the item.| Yes  
`price`| float| The base price of the item, such as 200.50 rupees for a Margherita Pizza.| Yes  
`markupPrice`| float| An optional higher price to strike off| No  
`inStock`| boolean| Indicates whether the item is available. For example, true means it’s in stock.| Yes  
`recommended`| boolean| Shows whether the item is recommended. For instance, true for the restaurant's signature dish.| No  
`isFavorite`| boolean| Indicates whether the item is marked as a favourite by customers. For example, true for a popular burger.| No  
`foodType`| string| Specifies the food type  
**ENUM** : "veg","non veg","egg”, “vegan”| Yes  
`tags`| array[string]| Keywords associated with the item, like "Spicy," "Gluten-Free,"|   
`variantGroupIds`| array[string]| Ids that link the item to variant groups. For example, a pizza linked to a "Size" group with variants like Small or Large.|   
`addOnGroupIds`| array[string]| Ids that link the item to add-on groups, such as "Extra Cheese" or "Dips.”|   
`nutritionalInfo`| Nutritional Info Object| Detailed nutrition details. For example, a sandwich may contain 300 calories, 10g of protein, and 5g of fat.|   
`billComponents`| Item Bill Components Object| Item-specific billing components, such as an additional "Packing Charge" and taxes| Yes  
`fulfillmentModes`| array[string]| Indicates supported modes, **ENUM** : "delivery”| Yes  
`sortOrder`| integer| Determines the display order. For example, 1 means it’s shown at the top of the category.| Yes  
`categoryId`| string| ID of the Parent subcategory.| Yes  
`subcategoryId`| string| ID of the Parent subcategory.|   
`ignoreOn`| object| Specifies what to ignore for a food item while billing. (For example, ignore tax)|   
`gstType`| string| Specifies whether the item is applicable for "goods" tax type (Restaurant Liable) or  
"services" tax type (Ownly Liable).|   
`timings`| string| Item Availability timing id.| No  
**NOTE** : If left blank, it is assumed to be enabled all day/week  
  
**Variant Group Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the variant group.| Yes  
`name`| string| The name of the variant group, such as "Size" or "Crust Type.”| Yes  
`variantIds`| array[string]| Ids that link the group to specific variants. For example, a "Size" group may have IDs referencing "Small," "Medium," and "Large" variants.| Yes  
`sortOrder`| integer| Determines the display order. For example, 1 means the variant group appears at the top of the item's customisation options.| Yes  
  
**Variant Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the variant.| Yes  
`name`| string| The name of the variant, such as "Large," "Thin Crust," or "Extra Spicy.”| Yes  
`price`| float| The price of the variant. For instance, 550.25 rupees for a large pizza.| Yes  
`markupPrice`| float| An optional higher price for premium variants. For example, 600.99 rupees for a large pizza with extra cheese.| No  
`inStock`| boolean| Indicates whether the variant is available. For example, true for in-stock items and false for out-of-stock options.| Yes  
`foodType`| string| Specifies the food type  
**ENUM** : "veg","non veg","egg”, “vegan”| Yes  
`addOnGroupIds`| array[string]| Links the variant to specific add-on groups. For example, a "Dips" group for pizza variants.| No  
`nutritionalInfo`| Nutritional Info Object| Nutritional details for the variant. For example, a large pizza variant might have 400 calories, 15g of protein, and 10g of fat.| No  
`fulfillmentModes`| array[string]| Indicates the delivery or pickup options for the variant.  
**ENUM** : delivery| Yes  
`variantGroupIds`| array[string]| Links the variant to its parent group. For example, the "Large" variant is part of the "Size" group.| Yes  
`billComponents`| Item Bill Components Object| Billing components for the variant, such as packing charges| No  
`sortOrder`| integer| Determines the display order.| Yes  
  
**Add On Group Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the add-on group.| Yes  
`name`| string| The name of the add-on group, such as "Dips," "Extra Toppings," or "Drinks.”| Yes  
`minimumNeeded`| integer| The minimum number of selections required. For example, a "Toppings" group might require at least 1 selection.| Yes  
`maximumAllowed`| integer| The maximum number of selections allowed. For instance, the "Dips" group might allow up to 3 selections.| Yes  
`addOns`| Add On Object| A list of available add-ons. For example, a "Toppings" group might include "Mushrooms," "Olives," and "Jalapeños.”| Yes  
`sortOrder`| integer| Determines the display order.| Yes  
  
**Add On Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the add-on.| Yes  
`name`| string| The name of the add-on, such as "Extra Cheese," "BBQ Sauce," or "Garlic Bread.”| Yes  
`price`| float| The price of the add-on. For example, 20 rupees for "Extra Cheese.”| Yes  
`inStock`| boolean| Indicates whether the add-on is available. For instance, true means it’s in stock.| Yes  
`foodType`| string| Specifies the type of food, such as "Veg," "Non-Veg," or "Egg." For example, a bacon add-on would be marked as "Non-Veg.”| Yes  
`nutritionalInfo`| Nutritional Info Object| Detailed nutritional information. For example, "Extra Cheese" might have 100 calories and 8g of fat.|   
`fulfillmentModes`| array[string]| Indicates how the add-on can be ordered. For example, a beverage add-on might be limited to "Dine-In" and "Pickup.”| Yes  
`sortOrder`| integer| Determines the display order. For instance, 1 means the add-on appears at the top of the options list.| Yes  
`imageUrl`| string| image url|   
  
**Item Bill Components Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`charges`| array[string]| List of charge identifiers applicable to the item| Yes  
`taxIds`| array[string]| A list of taxes identifiers| Yes  
  
**Nutritional Info Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`carbohydrate`| object| The carbohydrate content in the food. For example, 30g of carbohydrates in a serving of pasta.| No  
`fiber`| object| The dietary fiber content. For instance, 5g of fiber in a salad bowl.| No  
`protein`| object| The protein content in the food item. For example, 20g of protein in a chicken breast.| No  
`calorie`| object| The total caloric value. For instance, 400 kcal for a slice of pizza.| No  
`sodium`| object| The sodium content. For example, 200mg in a bowl of soup.| No  
`cholesterol`| object| The cholesterol content. For example, 50mg in a cheese sandwich.| No  
`foodAmount`| object| Amount of food. Merchant needs to provide these information in g, kg, ml or l.| No  
`minerals`| object| Information about mineral content, like 50mg of calcium or 20mg of iron.| No  
`totalSugar`| object| The total sugar content, such as 10g in a cookie.| No  
`addedSugar`| object| The additional sugar added during preparation. For instance, 5g in a soft drink.| No  
`totalFat`| object| The total fat content, such as 15g in a burger.| No  
`saturatedFat`| object| The saturated fat content. For instance, 5g in a buttery croissant.| No  
`transFat`| object| The trans fat content. For example, 1g in deep-fried snacks.| No  
`vitamins`| object| Information about vitamins, like Vitamin C (20mg) or Vitamin D (5mg).| No  
`servingInfo`| string| Additional serving information, such as "1 cup" or "2 pieces.”| No  
`additiveMap`| object| Details about additives, such as “Contains artificial sweeteners”**.**|  No  
`allergens`| object| Information about allergens. For example, "Contains peanuts.”| No  
`additionalInfo` | object| Any other relevant nutritional details, like "Gluten-free" or "Low sodium.”| No  
`salt`| object| The salt content in the item. For instance, **1.5g** of salt in chips.| No  
  
**Nutritional Value Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`value`| float| The numerical value of the nutrient. For instance, 200 for calories.| No  
`unit`| string| The unit of measurement, such as g (grams), mg (milligrams), or kcal (kilocalories).| No  
`name`| string| The name of the nutrient, such as "Protein" or "Vitamin A.”| No  
  
**Bill Components Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`charges`| array[Charge]| A list of additional charges, such as "Packaging Fee (35 rupees)"| Yes  
`taxes`| array[Tax]| A list of taxes| Yes  
  
**Order Bill Components Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`charges`| array[string]| list of charge identifier | Yes  
  
**Charge Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the charge.| Yes  
`name`| string| The name of the charge, such as "Delivery Fee" or "Convenience Charge.”| Yes  
`description`| string| Additional details about the charge.|   
`value`| float| The value of the charge.| Yes  
`type`| string| The type of charge, such as "Fixed" (e.g., 20 rupees per order) or "Percentage" (e.g., 5% of the order total).  
**ENUM** : “FIXED”, “PERCENTAGE”|   
`fulfillmentModes`| array[string]| Specifies where the charge applies.   
**ENUM** : Delivery| Yes  
`taxes`| array[string]| Links the charge to applicable tax IDs. For example, a "Service Charge" might have "TAX002" applied.| Yes  
  
**Tax Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the tax.| Yes  
`name`| string| The name of the tax, such as "CGST" or "SGST.”|   
`description`| string| Additional details about the tax. For example, "Applies to all food items.”| Yes  
`value`| float| The tax rate. For instance, 2.5% for CGST.| Yes  
`fulfillmentModes`| array[string]| Specifies where the tax is applicable. For example, a "Luxury Tax" might only apply to "Dine-In" orders.| Yes  
  
**Timing Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| A unique identifier for the timing.| Yes  
`days`| Day Object| A list of day-wise availability. For example, the restaurant might offer "Breakfast: Mon-Fri" and "Dinner: Sat-Sun.”| Yes  
  
**Day Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`day`| string| The day of the week. For instance, "Monday", "Tuesday", etc.| Yes  
`slots`| Slot Object| A list of time slots for the day. For example, breakfast on Monday might have a time slot of "08:00 - 11:00”| Yes  
  
**Slot Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`startTime`| string| The starting time for the slot in HH:MM format. For example, "09:00" for breakfast service.  
**NOTE** : use 24hr formate| Yes  
`endTime`| string| The ending time for the slot in HH:MM format. For example, "11:30" when breakfast ends.  
**NOTE** : use 24hr formate| Yes  
  
**Allergen Info Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`allergen`| string| The name of the allergen. For example, "Peanuts", "Gluten", or "Dairy.”|   
`allergenDesc`| string| A detailed description of the allergen. For instance, "Contains peanuts as an ingredient in the sauce.”|   
  
**Additional Info Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`info`| string| Any additional information about the food item. For example, "This dish is part of the Keto diet.”|   
`remark`| string| Remarks or warnings about the food item. For instance, "Spicy level: High." or "Not suitable for children under 3 years.”|   
  
**Ignore On Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`tax`| bool| True/False, to determine whether to consider tax on the food item for billing. For instance, if true, no tax will be added for the item.| No  
`discounts`| bool| Specifies whether the item is excluded from discounts. For example, if true, a premium dish marked as "Chef’s Special" will not receive any discounts even during promotions.| No  
  
**Meta Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`rxLocation`| RxLocation Object| Optional restaurant location coordinates.| No  
  
**RxLocation Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`latitude`| string| Latitude coordinate.| No  
`longitude`| string| Longitude coordinate.| No  
  
### Callback URL Request body

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`requestId`| string| Request ID of the queued menu processing| Yes  
`success`| bool| status of the request| Yes  
`errorMsgs`| array[string]| Generic error message| No  
`data`| array[Error]| List of resources which failed with type of error, ref_id of catalogue entity and reason| No  
  
### Error

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`resourceId`| string| Id of resource failed| Yes  
`type`| string| Resource Type  
**Allowed Value:**  
category  
subcategory  
item  
variantGroup  
addonGroup  
variant  
addon  
tax  
charge| Yes  
`reason`| string| The reason why it failed| Yes  
  
* * *

Sample Callback Request Body

In case of successful processing
    
    
    {
        "requestId": "c746a5cbeae74287b5b959b68a5f4d5d",
        "success": true
    }

In case of failure
    
    
    {
        "requestId": "c746a5cbeae74287b5b959b68a5f4d5d",
        "success": false,
        "data": [
            {
                "type": "item",
                "resourceId": "7011688",
                "reason": "item price cannot be negative"
            },
            {
                "type": "tax",
                "resourceId": "12764",
                "reason": "tax value cannot be negative"
            }
        ]
    }
    

* * *

Sample Request Body
    
    
    {
        "restaurant": {
            "id": "53349"
        },
        "categories": [
            {
                "id": "139714",
                "name": "Best in Pizza",
                "description": "Best in Pizza",
                "imageUrl": "http://image.jpg",
                "sortOrder": 7,
                "items": [],
                "subcategories": [
                    {
                        "id": "139716",
                        "name": "New Pizza",
                        "description": "New Pizzas everyday",
                        "imageUrl": "http://image.jpg",
                        "sortOrder": 1,
                        "items": [
                            {
                                "id": "701172",
                                "name": "Paneer Pizza",
                                "description": "spicy panner pizza",
                                "imageUrl": "http://img.jpg",
                                "price": 139,
                                "markupPrice": 199.9,
                                "inStock": true,
                                "recommended": false,
                                "foodType": "non veg",
                                "tags": [
                                    "spicy"
                                ],
                                "variantGroupIds": [
                                    "440072"
                                ],
                                "addonGroupIds": [
                                    "440084"
                                ],
                                "nutritionalInfo": {
                                    "carbohydrate": {
                                        "unit": "mg/g",
                                        "value": 1.1
                                    },
                                    "fiber": {
                                        "unit": "mg",
                                        "value": 60.0
                                    },
                                    "fat": {
                                        "unit": "mg",
                                        "value": 30.0
                                    },
                                    "protein": {
                                        "unit": "mg",
                                        "value": 10.0
                                    },
                                    "calorie": {
                                        "unit": "kcal",
                                        "value": 1.1
                                    }
                                },
                                "billComponents": {
                                    "charges": [
                                        "7795"
                                    ],
                                    "taxIds": [
                                        "12761",
                                        "12762",
                                        "12814",
                                        "12815"
                                    ]
                                },
                                "fulfillmentModes": [
                                    "delivery"
                                ],
                                "sortOrder": 5,
                                "categoryId": "139714",
                                "subcategoryId": "139716",
                                "ignoreOn": {
                                    "tax": false
                                }
                            }
                        ]
                    }
                ],
                "timings": "58681"
            },
            {
                "id": "134715",
                "name": "All New",
                "imageUrl": "http://image.jpg",
                "sortOrder": 1,
                "items": [
                    {
                        "id": "7021727",
                        "name": "Chicke  tikka",
                        "description": "Delicious chicken tikka",
                        "imageUrl": "http://image.jpg",
                        "price": 139,
                        "inStock": true,
                        "recommended": false,
                        "foodType": "non veg",
                        "tags": [
                            "info-services"
                        ],
                        "variantGroupIds": [],
                        "addonGroupIds": [],
                        "nutritionalInfo": {},
                        "billComponents": {
                            "charges": [
                                "7795"
                            ],
                            "taxIds": [
                                "12761",
                                "12762",
                                "12814",
                                "12815"
                            ]
                        },
                        "fulfillmentModes": [
                            "delivery"
                        ],
                        "sortOrder": 35,
                        "categoryId": "134715",
                        "subcategoryId": "132716"
                    }
                ]
            }
        ],
        "timings": [
            {
                "id": "58681",
                "days": [
                    {
                        "day": "Monday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Tuesday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Wednesday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Thursday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Friday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Saturday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    },
                    {
                        "day": "Sunday",
                        "slots": [
                            {
                                "startTime": "06:00",
                                "endTime": "11:00"
                            }
                        ]
                    }
                ]
            },
            {
                "id": "58719",
                "days": [
                    {
                        "day": "Wednesday",
                        "slots": [
                            {
                                "startTime": "11:30",
                                "endTime": "16:00"
                            }
                        ]
                    }
                ]
            }
        ],
        "orderBillComponents": {
            "charges": [
                {
                    "id": "7796",
                    "name": "Order level Charge",
                    "description": "",
                    "value": 30,
                    "type": "FIXED",
                    "taxes": [
                        "12763"
                    ]
                }
            ]
        },
        "addonGroups": [
            {
                "id": "440084",
                "name": "Amazing Desserts",
                "minimumNeeded": 0,
                "maximumAllowed": 10,
                "sortOrder": 3,
                "addOns": [
                    {
                        "id": "1595275",
                        "name": "Chocolate",
                        "price": 139,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 1,
                        "imageUrl": "http://image.jpg"
                    },
                    {
                        "id": "1295275",
                        "name": "Chicken Sausage",
                        "price": 39,
                        "inStock": true,
                        "foodType": "non Veg",
                        "nutritionalInfo": {},
                        "sortOrder": 2,
                        "imageUrl": "http://image.jpg"
                    }
                ]
            },
            {
                "id": "450102",
                "name": "Toppings",
                "minimumNeeded": 0,
                "maximumAllowed": 1,
                "sortOrder": 1,
                "addOns": [
                    {
                        "id": "1535340",
                        "name": "Chicken ",
                        "price": 0,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 146,
                        "imageUrl": ""
                    }
                ]
            },
            {
                "id": "460102",
                "name": "Choose One Cheese Burst Flavor (r)",
                "minimumNeeded": 0,
                "maximumAllowed": 1,
                "sortOrder": 1,
                "addOns": [
                    {
                        "id": "1565340",
                        "name": "Cheesy Cheese Burst",
                        "price": 0,
                        "inStock": true,
                        "foodType": "veg",
                        "sortOrder": 246,
                        "imageUrl": ""
                    }
                ]
            }
        ],
        "variantGroups": [
            {
                "id": "440072",
                "name": "Base",
                "variantIds": [
                    "1595518",
                    "1695518"
                ],
                "sortOrder": 1
            },
            {
                "id": "470072",
                "name": "Size",
                "variantIds": [
                    "1395518",
                    "1495518"
                ],
                "sortOrder": 0
            },
            {
                "id": "570072",
                "name": "Size",
                "variantIds": [
                    "2495518"
                ],
                "sortOrder": 0
            }
        ],
        "variants": [
            {
                "id": "1595518",
                "name": "crust",
                "price": 429,
                "inStock": true,
                "foodType": "veg",
                "variantGroupIds": [
                    "470072"
                ],
                "addonGroupIds": [],
                "billComponents": {
                    "charges": ["779123"]
                },
                "sortOrder": 0
            },
            {
                "id": "1395518",
                "name": "Regular",
                "price": 429,
                "inStock": true,
                "foodType": "veg",
                "addonGroupIds": [
                    "460102"
                ],
                "sortOrder": 0
            },
            {
                "id": "1495518",
                "name": "Large",
                "price": 529,
                "inStock": true,
                "foodType": "veg",
                "sortOrder": 1,
                "addonGroupIds": [
                    "450102"
                ]
            },
            {
                "id": "1695518",
                "name": "pan",
                "price": 129,
                "inStock": true,
                "foodType": "veg",
                "nutritionalInfo": {},
                "variantGroupIds": [
                    "570072"
                ],
                "sortOrder": 1,
                "addonGroupIds": null
            },
            {
                "id": "2495518",
                "name": "Large",
                "price": 729,
                "inStock": true,
                "foodType": "veg",
                "addonGroupIds": null,
                "sortOrder": 0
            }
        ],
        "billComponents": {
            "charges": [
                {
                    "id": "7795",
                    "name": "Packing Charge",
                    "description": "",
                    "value": 20,
                    "type": "FIXED",
                    "fulfillmentModes": [
                        "delivery"
                    ],
                    "taxes": [
                        "12764"
                    ]
                },
                {
                    "id": "7796",
                    "name": "Handling Charge",
                    "description": "",
                    "value": 30,
                    "type": "FIXED",
                    "fulfillmentModes": null,
                    "taxes": [
                        "12763"
                    ]
                }
            ],
            "taxes": [
                {
                    "id": "12761",
                    "name": "CGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12762",
                    "name": "SGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12763",
                    "name": "Delivery Charge Tax",
                    "description": "",
                    "value": 18,
                    "fulfillmentModes": null
                },
                {
                    "id": "12764",
                    "name": "Packing Charge",
                    "description": "",
                    "value": 5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12814",
                    "name": "SGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                },
                {
                    "id": "12815",
                    "name": "CGST",
                    "description": "",
                    "value": 2.5,
                    "fulfillmentModes": null
                }
            ]
        },
        "callbackUrl": "https://host.com/request-id",
        "meta": {
            "rxLocation": {
                "latitude": "12.9716",
                "longitude": "77.5946"
            }
        }
    }
      

* * *

Sample Response Body

* * *

200
    
    
    {
        "message": "Menu published successfully",
    }

* * *

400
    
    
    {
        "message": "error message",
        "code" : "400"
    }

* * *

Inventory Update

* * *

API to update the inventory details in Ownly Systems.

This endpoint can be used to update the inventory for items and options in the menu.

**Request URL**

**POST****/** api/v1/item-status

**Request Headers**

* * *

Header| Description  
---|---  
Authorization| Basic Auth  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`restId`| string| The unique identifier for the restaurant.| Yes  
`addOns` | array[string]| List of add-on identifiers whose stock status needs to be updated.| Yes  
`inStock`| boolean| Indicates the availability status. Example: true means available, false means out of stock. Applies to all specified items, variants, and add-ons.| Yes  
`items`| array[string]| List of menu item identifiers whose stock status is changing.| Yes  
`variants`| array[string]| List of variant identifiers whose stock status needs an update.| Yes  
`nextAvailableAt`| integer| Unix timestamp in milliseconds (13 digits) for when the out-of-stock food items will be restocked.  
_Note: We kindly recommend managing stock restoration directly from your side._|   
  
* * *

Sample Request Body
    
    
    {
        "restId": "53349",
        "addOns": [
            "1595275"
        ],
        "inStock": false,
        "items": [
            "701172"
        ],
        "variants": [
            "1595518"
        ],
        "nextAvailableAt": 1717209600000
    }

* * *

Sample Response Body

200
    
    
    {
        "message": "Item Inventory updated successfully"
    }

400
    
    
    {
        "error": "error message"
    }

* * *

Order Management

* * *

Order Relay

* * *

API to relay the information of a new order placed by the end user on Ownly System to POS provider.

**Request URL**

**POST****/** api/v1/order/

**Request Headers**

* * *

Header| Description  
---|---  
key| <Key>  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`orderInfo` | Order Info Object| The orderInfo object holds the key details about the order itself, such as the order ID, restaurant ID, order type (e.g., delivery, takeaway), discounts and charges like subtotal, taxes, and total. It also includes information like payment mode, preparation time, and delivery mode.| Yes  
`payment`| Payment Object| The payment object outlines the payment details for the order, including the method of payment (e.g., cash, card, UPI), the payment status (e.g., paid, unpaid), and amounts (paid, balance).| Yes  
`customer`| Customer Object| The customer object contains personal details about the customer placing the order, such as their first name, last name, and optional masked phone number.| Yes  
`items` | Item Object| The item object provides detailed information about the individual menu items in the order, including the item ID, name, quantity, price, and associated charges or instructions.  
| Yes  
`otp`| OTP Object| One-time passwords for pickup and drop verification.|   
`prepTimeDetails`| Prep Time Details Object| Predicted kitchen preparation time and allowed adjustment thresholds. Omitted when not provided.|   
  
**Order Info Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`orderId`| string| The unique identifier for the order.| Yes  
`restId`| string| The unique identifier for the restaurant.| Yes  
`instruction`| string| Special instructions provided by the customer. For example, "Please make it extra spicy".| No  
`status`| string| The current status of the order.   
**ENUM** : “placed”| Yes  
`subTotal`| float| The subtotal amount of the order. This is the total price of the items excluding taxes and charges. When items have `itemDiscounts`, it is the total at listed prices, before item discounts.| Yes  
`totalPackingCharge`| float| Total charge for packing collected|   
`totalTaxes`| float| The total tax amount| Yes  
`createdAt`| int| The Unix timestamp when the order was placed.| Yes  
`total`| float| The total amount after adding taxes and charges.  
total = subtotal + charges + taxes| Yes  
`deliveryMode`| string| The mode of delivery. Possible values:   
**ENUM:** “self_delivery”, “delivery”|   
`discounts`| array[Discount Object]| Discounts applied to the order. Omitted when none exist.|   
  
**Discount Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`scope`| string| Where the discount applies.  
**ENUM:** `CART` — Discount applies to the entire cart / order total; `ITEM` — Reserved. Item-level discounts are not sent here; they are sent in `items[].itemDiscounts`.| Yes  
`value`| float| Discount value — meaning depends on `type`.| Yes  
`type`| string| How `value` should be interpreted.  
**ENUM:** `PERCENTAGE` — Percentage-based discount. `value` is the percentage (e.g. 10 = 10% off); `FIXED` — Fixed-amount discount. `value` is the fixed discount amount in currency units (e.g. 50.9 = ₹50.90 off).| Yes  
  
**Payment Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`mode`| string| The mode of payment used. For example, "online".| Yes  
`status`| string| The current payment status. Possible values: "paid"| Yes  
`amountPaid`| float| The amount paid by the customer. For example, 500.00 rupees.| Yes  
  
**Customer Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`firstName`| string| The customer's first name. For example, "John".| Yes  
`lastName` | string| The customer's last name. For example, "Doe".| Yes  
`phoneNumber`| string| Customer phone; masked number (e.g. partially redacted for privacy).| No  
  
**OTP Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`pickup`| integer| OTP for pickup verification.| No  
`drop`| integer| OTP for drop-off verification.| No  
  
**Prep Time Details Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`predictedPrepTime`| integer| Initial kitchen preparation time in minutes. For example, 15.| No  
`maxIncreaseThreshold`| integer| Maximum minutes the restaurant may increase `predictedPrepTime`. Allowed maximum = `predictedPrepTime` \+ `maxIncreaseThreshold` (e.g. 15 + 3 = 18).| No  
`maxDecreaseThreshold`| integer| Maximum minutes the restaurant may decrease `predictedPrepTime`. Allowed minimum = `predictedPrepTime` − `maxDecreaseThreshold` (e.g. 15 − 5 = 10).| No  
  
If `prepTimeDetails` is omitted, continue with the existing preparation time workflow.

**Item Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`itemId`| string| The unique identifier for the item.| Yes  
`name`| string| The name of the item. For example, "Chicken Biryani".| Yes  
`quantity`| integer| The quantity of the item. For example, 2.| Yes  
`unitPrice`| float| The price per unit of the item. For example, 250.00 rupees. This is the listed price, before any discount. When the item has `itemDiscounts`, the discount is not applied to `unitPrice`; it is given separately in `itemDiscounts`.| Yes  
`taxes`| array[Taxes Object]| The tax details for the item.| Yes  
`charges` | array[Charges Object]| Additional charges applicable for the item.| Yes  
`instruction`| string| Special instructions for the item. For example, “Extra Spicy”.| No  
`variants`| array[Variants Object]| The variant details for the item (e.g., size or type).| Optional Condition  
`addOns`| array[Add On Object]| Add Ons that can be associated with the food item.| Optional Condition  
`itemDiscounts`| array[Item Discount Object]| Discounts applied to this item (and its variants). Omitted when the item has no discount. At most one entry per item. These are **not** repeated in `orderInfo.discounts`.| No  
  
**Item Discount Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| The unique identifier of the offer that produced the discount.| Yes  
`title`| string| The display name of the offer. For example, "First Off".| Yes  
`mode`| string| How the offer is configured.  
**ENUM:** `PERCENTAGE` or `FIXED`. Informational only; use `amount` for the discount value.| Yes  
`value`| float| The configured discount: a percentage when `mode` is `PERCENTAGE` (e.g. 20 = 20% off), or an amount in currency units when `FIXED`. Informational only.| Yes  
`amount`| float| Total discount for the whole line in currency units: the item plus all its discounted variants, multiplied by `quantity`. Equals `itemAmount` \+ `variantAmount`. This is the amount to subtract from the item `subTotal`.| Yes  
`itemAmount`| float| The part of `amount` that comes from the base item, multiplied by `quantity`.| Yes  
`variantAmount`| float| The part of `amount` that comes from the item's variants (including nested variants), multiplied by `quantity`. 0 when no variant is discounted.| Yes  
  
  * For an item with `itemDiscounts`, `unitPrice` (item and variants) and the item `subTotal` are the listed prices **before** the discount. The amount charged for the line is `subTotal` − `amount`.
  * The item `total` is the amount charged for the line after the discount: `subTotal` − `amount` \+ item taxes. Taxes are calculated on the discounted amount.
  * `orderInfo.subTotal` is the sum of the item `subTotal` values, i.e. before item discounts. `orderInfo.total` is the amount payable and is not changed by item discounts, so `total` = `subTotal` − item discounts − order-level (`CART`) discounts + taxes + charges.
  * Discounted variants carry their own `discountAmount` (see Variants Object). Add-ons are not discounted.
  * Items without a discount are unchanged: no `itemDiscounts`, and the prices are the charged prices.
  * Item-level discounts are never aggregated into `orderInfo.discounts`, which only carries order-level (`CART`) discounts.



**Variants Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| The unique identifier for the variant.| Yes  
`name`| string| The name of the variant. For example, "Large".|   
`unitPrice`| float| The price of the variant. For example, 100.00 rupees. This is the listed price, before any discount.| Yes  
`discountAmount`| float| The discount on this variant for the whole line, i.e. the per-unit discount × item `quantity`. Present only when the variant is discounted. The sum over all variants equals `variantAmount` in the Item Discount Object.| No  
`variants`| array[Variants Object]| List of Nested variant details.| Optional Condition  
`addOns` | array[Add On Object]| List of Additional Add Ons associated with the variant.| Optional Condition  
  
**Add On Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`id`| string| The unique identifier for the add-on.| Yes  
`name`| string| The name of the add-on. For example, "Extra Cheese".| Yes  
`unitPrice` | float| The price of the add-on. For example, 50.00 rupees.| Yes  
  
**Taxes Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`title`| string| The name of the tax. For example, "SGST".| Yes  
`value`| float| The tax amount. For example, 25.00 rupees.| Yes  
`percentage` | float| The tax percentage. For example, 2.50.| Yes  
`liabilityOn`| string| `restaurant` or `aggregator`| Yes  
  
**Charges Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`title`| string| The name of the charge. For example, "Delivery Charge".| Yes  
`value` | float| The amount of the charge. For example, 30.00 rupees. | Yes  
`liability_on`| string| `restaurant` or `aggregator`| Yes  
  
Sample Request Body
    
    
    {
      "orderInfo": {
        "orderId": "ORD123456",
        "restId": "REST1001",
        "instruction": "Make it spicy",
        "status": "placed",
        "subTotal": 500.0,
        "totalPackingCharge": 20.0,
        "totalTaxes": 45.0,
        "createdAt": 1717046400,
        "total": 565.0,
        "deliveryMode": "delivery",
        "discounts": [
          {
            "scope": "CART",
            "value": 10,
            "type": "PERCENTAGE"
          }
        ]
      },
      "payment": {
        "mode": "online",
        "status": "paid",
        "amountPaid": 565.0
      },
      "customer": {
        "firstName": "John",
        "lastName": "Doe",
        "phoneNumber": "98******10"
      },
      "otp": {
        "pickup": 1234,
        "drop": 1244
      },
      "prepTimeDetails": {
        "predictedPrepTime": 15,
        "maxIncreaseThreshold": 3,
        "maxDecreaseThreshold": 5
      },
      "items": [
        {
          "itemId": "ITEM001",
          "name": "Chicken Biryani",
          "quantity": 2,
          "unitPrice": 312.5,
          "instruction": "Extra Spicy",
          "itemDiscounts": [
            {
              "id": "OFFER001",
              "title": "First Off",
              "mode": "PERCENTAGE",
              "value": 20,
              "amount": 175.0,
              "itemAmount": 125.0,
              "variantAmount": 50.0
            }
          ],
          "taxes": [
            {
              "title": "SGST",
              "value": 12.5,
              "percentage": 2.5,
              "liability_on": "restaurant"
            },
            {
              "title": "CGST",
              "value": 12.5,
              "percentage": 2.5,
              "liability_on": "restaurant"
            }
          ],
          "charges": [
            {
              "title": "Packing Charge",
              "value": 10.0,
              "liability_on": "restaurant"
            }
          ],
          "variants": [
            {
              "id": "VAR001",
              "name": "Family Pack",
              "unitPrice": 125.0,
              "discountAmount": 50.0,
              "variants": [],
              "addOns": [
                {
                  "id": "ADDON001",
                  "name": "Extra Raita",
                  "unitPrice": 20.0
                }
              ]
            }
          ],
          "addOns": [
            {
              "id": "ADDON002",
              "name": "Extra Salad",
              "unitPrice": 15.0
            }
          ]
        }
      ]
    }

Sample Response Body

200
    
    
    {
        "message": "Order Details successfully communicated."
    }

400
    
    
    {
        "error": "error message"
    }

* * *

Order Status Exchange

* * *

API to exchange the order status between the Ownly system and downstream system. Both system will expose status APIs to exchange status of the order

Restaurant cancellation post-acceptance uses the same `POST /api/v1/order-status` endpoint.

**Request URL**

**POST****/** api/v1/order-status

**Request Headers**

* * *

Header| Description  
---|---  
key| <Key>  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`orderId` | string| Ownly orderId| Yes  
`restId` | string| resturant id|   
`status`| string| Contains the new status of the order.  
**Allowed values:**  
`RESTAURANT_ACCEPTED` — POS should send  
`RESTAURANT_CANCELLED` — POS should send  
`CUSTOMER_CANCELLED` — Ownly will send  
`FOOD_READY` — POS should send| Yes  
`reason`| string| Cancellation reason code. Required when `status` is `RESTAURANT_CANCELLED` (POS should send). See **Cancellation Reason** below for allowed values.| Yes for cancellation  
`reasonDetails`| string| Free-text cancellation details. Required when `reason` is `other`. Must not be sent for any other reason value.| Conditional  
`finalPrepTime`| integer| Final kitchen preparation time in minutes selected by the restaurant. Sent with `RESTAURANT_ACCEPTED`. When `prepTimeDetails` was present on the order, the value must stay within `predictedPrepTime` ± the given thresholds.|   
  
**Cancellation Reason**

**Enum**| **Meaning**  
---|---  
`item_out_of_stock`| One or more items required for the order are unavailable  
`store_closed`| Restaurant is closed  
`store_busy`| Restaurant cannot fulfil the order due to high load  
`other`| Cancellation does not match any predefined reason  
  
**Validation Rules**

  * `reason` is mandatory for a cancellation.
  * Only the documented enum values are accepted.
  * `reasonDetails` is mandatory and must be a non-empty string when `reason` is `other`.



Sample Request Body

**Restaurant accepted**
    
    
    {
      "orderId": "1783513160580978958",
      "restId": "10454115",
      "status": "RESTAURANT_ACCEPTED",
      "finalPrepTime": 18
    }

**Standard cancellation reason**
    
    
    {
      "orderId": "1783513160580978958",
      "restId": "10454115",
      "status": "RESTAURANT_CANCELLED",
      "reason": "item_out_of_stock"
    }

**Other cancellation reason**
    
    
    {
      "orderId": "1783513160580978958",
      "restId": "10454115",
      "status": "RESTAURANT_CANCELLED",
      "reason": "other",
      "reasonDetails": "Kitchen equipment is not operational"
    }

Sample Response Body

200
    
    
    {
        "message": "Order Status exchanged successfully"
    }

400
    
    
    {
        "message": "error message"
    }

* * *

Call Masking

* * *

API to retrieve a masked contact number and OTP for initiating a call between two entities for a given order. Use the `from` and `to` query parameters to specify the origin and target entities.

**Request URL**

**GET****/** api/v1/contact

**Request Headers**

* * *

Header| Description  
---|---  
key| <Key>  
Accept| application/json  
  
**Query Parameters**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`orderId`| string| Unique string identifier for the order. For example, "17277272828828".| Yes  
`from`| string| Origin entity initiating the contact. For example, "restaurant".| Yes  
`to`| string| Target entity receiving the contact. For example, "customer".| Yes  
  
**Response Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`number`| string| Masked contact number for the call.| Yes  
`otp`| string| 6-digit PIN for call verification.| Yes  
  
Sample cURL
    
    
    curl --location 'https://api.baseurl.com/api/v1/contact?orderId=172282882929&from=restaurant&to=customer' \
    --header 'Accept: application/json'

Sample Response Body

200
    
    
    {
      "number": "1234567890",
      "otp": "482901"
    }

400
    
    
    {
        "error": "error message"
    }

* * *

Rider Management

* * *

Rider Status Update

* * *

API for updating the order delivery status from Ownly Systems.

**Request URL**

**POST****/ <upstream-host>/**api/v1/rider-status

**Request Headers**

* * *

Header| Description  
---|---  
key| <Key>  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`orderId` | string| Unique identifier for the order for which the rider status is being updated.| Yes  
`status`| string| The current status of the rider for the respective order. **Allowed values** : RIDER_ASSIGNED, RIDER_AT_STORE, OUT_FOR_DELIVERY, REACHED_DROP_LOCATION, DELIVERED.| Yes  
`riderDetails`| Rider Details Object| An object containing rider information. Each object includes the rider's name and phone number.| Yes  
  
**Rider Details Object**

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`name`| string| The name of the assigned rider. For example, "Ram" is the name of the delivery executive handling the order.| Yes  
`phone`| string| The phone number of the rider. For example, "98******10" refers to the contact number of the assigned delivery executive.| Yes  
  
Sample Request Body
    
    
    {
      "orderId": "10454115",
      "status": "OUT-FOR-DELIVERY",
      "riderDetails": {
        "name": "Ram",
        "phone": "9******210"
      }
    }

Sample Response Body

200
    
    
    {
        "message": "Delivery Status updated successfully."
    }

400
    
    
    {
        "error": "error message"
    }

* * *

Store Management

* * *

Store Status

* * *

API to enable/disable a store on Ownly Systems.

**Request URL**

**POST****/** api/v1/store-status

**Request Headers**

* * *

Header| Description  
---|---  
key| <Key>  
  
**Request Body**

* * *

**Parameter**| **Type**| **Description**|  Required  
---|---|---|---  
`restId`| string| Unique identifier of the restaurant for which status needs to be updated.| Yes  
`orderingEnabled`| boolean| This indicates the current status of the Restaurant (whether it is accepting new orders or not). For example, true indicates that Restaurant is open for new orders.| Yes  
`nextAvailableAt`| int| Unix timestamp (in seconds) | No  
`reason`| string| reason for store closure| No  
  
Sample Request Body
    
    
    {
        "restId": "b7hi36eg",
        "orderingEnabled": true
    }

Sample Response Body

200
    
    
    {
        "message": "Restaurant status successfully updated."
    }

400
    
    
    {
        "error": "error message"
    }

* * *

* * *

[![](https://www.notion.so/icons/book_green.svg)Guides](Guides%201fa2f48af064812191d2e2b332e81ebf.html)

[![](https://www.notion.so/icons/key_green.svg)Authentication](Guides%201fa2f48af064812191d2e2b332e81ebf/Authentication%201fa2f48af06481f58d66ed3174167be6.html)

---

# Guides

![](Guides%201fa2f48af064812191d2e2b332e81ebf/POS.png)

![](https://www.notion.so/icons/book_green.svg)

# Guides

* * *

ChangeLog

  * 25-04-2025
    * Added the 1st version of the document



# Introduction

* * *

The document acts as a reference for the downstream systems with whom Ownly will be integrating for menu, order, order status exchange, item inventory, and restaurant status.

# Menu Integration

* * *

Menu Integration involves populating the Menu for a restaurant on Ownly automatically via the API push from downstream system. Ownly system will provide an endpoint for downstream system to publish the menu. There are no partial updates while pushing the menu, every time a new version of the menu overrides the existing version.

ℹ️

Ownly will expose an API for pushing the menu from downstream systems

# Order Relay

* * *

Order relay deals with relaying the order details to downstream system from the Ownly system. Every time a new order is placed, the same will be relayed to downstream system.

ℹ️

Downstream system need to expose endpoint to relay the order from Ownly system

# Order Status Exchange

* * *

Once the order is placed, it goes through a life cycle. The status is exchanged between both the systems.

Order acceptance, order rejection, marking food ready are expected to be pushed from downstream system to the Ownly system.

Once the order is placed are pushed, Order dispatch, completion, and order cancellation from the Ownly system to downstream system

ℹ️

  1. Downstream system need to expose API to update the order status from Ownly


  2. Ownly will expose an API to get the order status from downstream system



# Item Inventory

* * *

Item Inventory gives the capability to update the status of the stock of an item/addOn/variant. Downstream will hit Ownly API with the details of the stock.

ℹ️

Ownly will expose endpoint for Item inventory status update

# Restaurant Status

* * *

Restaurant status gives the capability to update the status to on/off

ℹ️

Ownly will expose an endpoint to update stores availability

# Order Life Cycle

* * *

Flow Diagram

* * *

[![](Guides%201fa2f48af064812191d2e2b332e81ebf/order_delivery_flow-Page-1.drawio.png)](Guides%201fa2f48af064812191d2e2b332e81ebf/order_delivery_flow-Page-1.drawio.png)

* * *

[![](https://www.notion.so/icons/dining_green.svg)Restaurant Menu & Order Management Integration](../index.html)

[![](https://www.notion.so/icons/key_green.svg)Authentication](Guides%201fa2f48af064812191d2e2b332e81ebf/Authentication%201fa2f48af06481f58d66ed3174167be6.html)

---

# Authentication

![](Authentication%201fa2f48af06481f58d66ed3174167be6/POS.png)

![](https://www.notion.so/icons/key_green.svg)

# **Authentication**

The downstream system can use below type of authentication

  * Basic Auth 



* * *

[![](https://www.notion.so/icons/book_green.svg)Guides](../Guides%201fa2f48af064812191d2e2b332e81ebf.html)

[![](https://www.notion.so/icons/swap-horizontally_green.svg)API Documentation](../API%20Documentation%201fa2f48af06481b78f71f34f45c13e81.html)

---
