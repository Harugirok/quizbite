# Search-only publication (V0.7I)
The site is already publicly accessible. Search-only makes its 31 anonymous quiz pages discoverable without changing the existing collection behavior. Privacy review is not complete; the operator must assess applicable obligations before promotion. This is not a legal approval or a guarantee of compliance. Do not activate analytics or advertising. Full --public mode continues to require all real review flags and final notice.

After successful CI and explicit operator acknowledgement of remaining review, set Cloudflare quizbite Settings > Builds:
- Production branch: release/v0.7h-search-readiness
- Build command: python3 tools/build_workers.py --search-only --accept-pending-privacy-review
- Deploy command: npx wrangler deploy
- Root: /
Keep main and existing GitHub Pages intact. Check latest deployment, then GET root and category, verify no global noindex, verified Naver meta and Google file, no tracking, 404 on internal files, robots.txt and sitemap.xml. Sitemap should contain 31 new-host URLs. Only then submit sitemap.xml to both search consoles. Rollback to previous deployment if any check fails. Keep review open and seek appropriate advice about applicable provider terms, transfers, children's data and retention; no fabricated confirmations.
