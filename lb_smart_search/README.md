# LB Smart Search for Odoo 18
Install lb_fresh_market and the bilingual lb_live_search 18.0.2.0.0 before this add-on. Extract into custom_addons, restart Odoo, update Apps List, remove the Apps filter and install LB Fresh Basket Smart Search. Refresh /market. Voice search is optional.

This replaces the bilingual live search JavaScript asset and retains its existing endpoint and access rules. Recheck the asset path and merge custom JS changes when updating lb_live_search. Uninstall to restore its original JS.

Only when both lists are empty, one alternate query may be tried. Uses a bundled grocery vocabulary, one spelling edit for words of at least four characters and a biscuit alias. Ambiguous matches are skipped. The highlighted link searches the corrected spelling. Enter without a selection submits the original query. This does not modify the standard shop search engine. No AI or audio processing required.

Test with node lb_smart_search/test.cjs and then type mlik, rcie, arissi and அரிசீ on /market with matching published products. Confirm normal matches and keyboard selection. The standalone preview uses sample products only.
