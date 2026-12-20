# LB Fresh Basket bilingual search | Odoo 18
This is version 18.0.2.0.0 of lb_live_search. Keep a backup of the old code and database. Merge any local edits before replacing the lb_live_search folder in custom_addons. Never run two copies. Requires lb_fresh_market V5. No Tamil language pack, API token, subscription or AI service is required.

## Upgrade
Stop your local server. From your Odoo directory in the active virtual environment run:

    ./odoo-bin -c odoo.conf -d do_ob -u lb_live_search --stop-after-init

For a first installation change -u to -i. Start Odoo again and hard-refresh /market. The database upgrade is essential for the new columns and the initial index of existing records. Allow extra time for large catalogues. Test on staging first.

## Product setup
Open a product template and select Fresh Basket. Enter its Tamil name to display in the live results and Extra search names for local spellings, brands and aliases. These are searchable website fields, so enter only public product information. Saving updates the stored index. Original product names are preserved. The dictionary matches whole grocery terms in the base English name, Tamil name, manual aliases and LB pack description. Additional aliases can be entered for words outside the dictionary. Tamil names entered only as website translations should also be entered in the Tamil name field if you want them included in the stored index. Related product types can match the same word. This is a dictionary, not unrestricted translation or typo correction.

Examples: Ponni Rice → பொன்னி அரிசி, arisi. Milk → பால், paal. Tea → டீ, தேநீர். Sugar → சர்க்கரை, seeni. Pack search recognizes common 5kg / 5 kg / 5கிலோ formats. No weight conversion. Use spaces between query words. For an unusual spelling add a product alias. Changes to lexicon.py itself require recomputation of stored fields. Per-product edits recompute automatically.

## Coverage
Live results on LB header pages show up to 6 published products and 3 departments, with keyboard navigation and price information from Odoo. Tamil names are shown when entered. Search works for typed Tamil, English and listed Romanized Tamil words. The standard website product search detail hook adds the same product field for /shop. Existing Odoo filters, ranking and any third-party search overrides still apply. This does not change the native mobile API or Ask LB. Clients need a Tamil input method for Tamil script. Existing rotating placeholders may still appear if animations are enabled.

## Checks
Run python tools/check_bilingual.py and node tools/check.js. The included Odoo integration tests require a disposable database configured with a public website. Run with -i lb_live_search --test-enable --test-tags /lb_live_search --stop-after-init. Test a guest, a portal account, a private product, pricing, an alternate website and customer-specific catalogue restrictions before going live. If your theme replaces the form, retain .lb-tools form[role="search"] input[name="search"].
