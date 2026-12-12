# Quiz Bite V0.7F Workers migration candidate

Confirmed target: https://quizbite.harugirok-lab.workers.dev/ . Owner reports current site opens. Existing live GitHub Pages and Cloudflare production main stay unchanged. This branch is NOT production-deployed.

## Build and settings (after approval, not yet configured)
- Production branch currently main. Do not switch to this branch or enable an auto-deploy until approved.
- Root directory /; Build command `python3 tools/build_workers.py`; Deploy command `npx wrangler deploy`. Wrangler config only uploads dist, uses explicit worker name quizbite, trailing slash canonical routes, normal 404.
- Default candidate deliberately noindex (HTML + _headers), no sitemap published, both GA and manual CF analytics off. No old host verification file, ads, developer files, or repository root upload. Verify dashboard automatic injection separately.
- For eventual public build: finalize privacy policy for actual provider/retention/rights/children and approved analytics choices; remove draft flags only after review. Explicit public mode `python3 tools/build_workers.py --public --policy-reviewed` then generates new 31-URL sitemap and robots declaration. No automatic promotion.
- Root and 30 category canonical and OG URLs use new hostname. About/privacy/contact reachable from homepage; info pages keep noindex. Shared links use current origin; legacy host remains available, but browser storage is origin-specific. Do not redirect legacy yet. Search verification files for new host and Naver token must be obtained from owner consoles.
- For verification after deployment: visit root and category routes, inspect canonical, HTTP 200, share links, robots and sitemap (public only); verify 404, no source files, no unintended metrics tags, noindex removal only when approved. Then register new host in Google/Naver, and review old-host redirect/canonical and Math Bite link separately. Check AdSense acceptance of workers.dev site before monetization; no approval assumed.
- Cloudflare references: https://developers.cloudflare.com/workers/static-assets/binding/ and https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/
