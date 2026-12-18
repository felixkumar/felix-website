# Ask LB · Odoo 18 shopping assistant

## Install
Keep lb_fresh_market V5 installed. Extract the lb_ai_shopper folder beside it under custom_addons. Back up the staging database, stop your local Odoo process and activate its normal Python environment. From your Odoo source directory run:

    ./odoo-bin -c odoo.conf -d do_ob -i lb_ai_shopper --stop-after-init

Use your actual configuration file if different. Restart Odoo and hard-refresh /market. Alternatively restart, update Apps List in developer mode and install LB Fresh Basket - AI Shopping Assistant. Python requests must be installed in the Odoo environment. There is no OpenAI SDK requirement. No other LB files need editing.

The floating Ask LB button appears on pages using lb_fresh_market.navigation, including /market, /fresh/departments and /fresh/picks. Native shop pages and a separate mobile app are unchanged. To remove, uninstall this module and refresh the site's frontend assets.

## Local shopping
Try “Breakfast under ₹200”, “rice and oil under ₹500”, “tea and biscuits under ₹150”, “snacks”, “gym”, “அரிசி மற்றும் பால்” or a product name. Each message is independent. This is catalogue search with presets and a limited Tamil grocery dictionary, not a Tamil conversation model. Edit ALIASES and GROUPS in engine.py and restart for new synonyms.

The shopper's underlying website and product permissions are used. Matching is by name, in the current website language. The module inspects up to four matches per search term (six terms maximum) and proposes up to six unique products. Prices come from the default website combination. Stock restrictions are checked when available through combination information. Always review variant, availability, final taxes, offers and price on the product page.

Use explicit budget phrases like “under ₹200” or “within Rs. 500”. Budget is an inclusive ceiling in shop currency, before fees. The planner selects one unit per suggestion, in request order, preferring cheaper matches within the limited selection. It does not optimize the entire catalogue, enforce a particular pack size, calculate multiple quantities or guarantee every requested item. It never edits the cart, places orders, starts payments or reserves stock. Product cards open normal Odoo product pages. This assistant cannot certify nutrition, allergens or medical suitability.

## Optional AI query interpretation
The default is local only. For AI, supply LB_SHOPPER_OPENAI_KEY through the Odoo server's environment or secret manager and restart all workers. On your Mac you can set it in your local run configuration's environment variables. Never put the key in XML, browser JavaScript, a shared configuration export or this module. LB_SHOPPER_MODEL is optional and defaults to gpt-4.1-mini. Choose a model available to your API project supporting structured outputs on the Responses API.

With the key present a signed-in customer can check the AI box for one question. A valid session CSRF token is required. Guests always use local search. Only the submitted text and fixed instructions/schema are sent to OpenAI with store=false. No prior conversation, product records, shipping address fields or order data are appended. The customer's own message can contain personal information. The assistant warns customers, skips AI for messages containing @ or long digit runs, and does not persist chat transcripts in its own database. Review external data handling, platform logs, customer disclosure and provider terms before enabling. API calls may incur charges. Removing the environment key and restarting disables cloud requests.

The model returns search keywords only. Budget extraction and pricing remain local. Errors, empty AI output or exhausted AI limits use the local parser. Ask LB labels the response mode. To protect worker capacity, use appropriate reverse-proxy throttling on /lb/assistant/ask and configure proxy_mode correctly. Built-in per-minute limits are per worker (24 requests per remote IP, 5 AI calls per user, 25 AI calls overall per worker). These are not a billing cap. Configure provider usage controls separately. All websites in this installation using the LB navigation share this configuration.

## Checks
Run python tools/check.py from this directory for offline logic tests using a simulated API response. Run the included HttpCase on a disposable public eCommerce test database with the LB theme available:

    ./odoo-bin -c odoo.conf -d TEST_DB -i lb_ai_shopper --test-enable --test-tags /lb_ai_shopper --stop-after-init

Test private-shop restrictions, public and portal users, unpublished products, discounts, currency, hidden zero prices, phone layouts and multiwebsite rules before launch. If you have custom rules restricting product visibility beyond Odoo's standard website domain and record rules, apply them to this endpoint too. The HTML preview uses an offline sample catalogue and never calls your server.
