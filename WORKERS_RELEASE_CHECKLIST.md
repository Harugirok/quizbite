# V0.7G deployment checklist — owner approval and dashboard steps
Target https://quizbite.harugirok-lab.workers.dev/ ; GitHub Pages stays intact.

## Verified baseline
V0.7F CI run 48955442281 succeeded. V0.7G adds actual Wrangler local HTTP + browser smoke tests; check its CI before any dashboard change. No direct Cloudflare deployment has been made.

## Candidate deployment only (noindex, analytics OFF)
1. In Cloudflare quizbite > Settings > Builds, verify the GitHub disconnected banner is absent. Keep automatic production builds off while changing settings if possible. Do not use main to deploy repository root. Set production branch to develop/v0.7d-ads-readiness (this branch) ONLY after its V0.7G CI passes and with owner consent. Root /, build command python3 tools/build_workers.py, deploy command npx wrangler deploy. Do not pass --public or --policy-reviewed yet. Disable automatic nonproduction preview builds if enabled. Save and trigger a new build from the checked commit.
2. Confirm actual worker deploy uses dist only, then check homepage, category, share button, 404 for /tools/questions.json, noindex response header and HTML meta, and no GA/CF beacon or dashboard automatic injection. Confirm no unintended analytics requests; logs settings need review. Record the previous deployment for rollback in Cloudflare.
3. The current candidate is not the final search-indexable release. Existing GitHub Pages links remain usable; browser history and consent are per origin. Keep main and old URL unchanged.

## Owner policy confirmation required before indexable release
- Confirm email inbox receives messages (harugirok.review@gmail.com), operator name, intended retention/deletion practices for email and requests.
- Confirm Cloudflare Workers Logs retention, processing regions / transfer arrangements and whether Web Analytics auto-injection is enabled. Candidate code disables both GA and manual CF analytics. Do not invent terms or retention periods.
- Confirm child-related treatment and required disclosures for the intended audience.
- Only after review: write final notice, remove draft markers, explicitly approve release, test public build and deploy; register the new URL in Google Search Console and Naver, use new ownership tokens and sitemap. Re-enable analytics only after account/consent and policy checks; then measure. Keep ads off until separately approved.
- Cloudflare dashboard settings are not controlled by GitHub tool. Current live URL, settings and deployment outcome must be verified from owner dashboard/browser.
