# LB Voice Search for Odoo 18
Install the bilingual version of lb_live_search first. Extract lb_voice_search into custom_addons, restart Odoo, update Apps List, clear the Apps filter, then install LB Fresh Basket Voice Search. Refresh /market. No XML edits or API key required.

The existing .lb-tools search form must contain input[name="search"] with a form role of search. Choose Tamil (default) or EN and tap the microphone. Allow access and speak one product. Tap again or press Escape to cancel. The normalized query is editable. Existing live search controls product matches. Quantities filter pack sizes and never change cart quantities. Examples include அரை லிட்டர் பால் and one kg rice. Language recognition and pack matching depend on the browser and catalogue.

Use HTTPS or localhost. Browser speech services may transmit audio for processing. Inform shoppers before enabling. This module does not record or store audio. Recognized queries use existing storefront search and its logging policy. Check microphone permissions separately inside Android apps. Unsupported browsers retain typing.

Run node lb_voice_search/test.cjs from the addons directory for simulated events. Test in a staging browser with both languages, blocked permission, cancellation and normal typing before production.
