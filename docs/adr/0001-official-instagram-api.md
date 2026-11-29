# Read Instagram through the official API, not scraping

We read Source Accounts' posts through Instagram's official Graph API (Business Discovery) rather than scraping the website or paying a scraping service. Scraping breaks Instagram's terms, risks a ban on the seller's own account, and breaks whenever Instagram changes its pages. We accept the trade-off that only Business and Creator accounts can be watched, and that accounts hiding their like counts give us comments but no likes.

## Considered Options

- **Scraping instagram.com directly**: rejected because of terms-of-service and account-ban risk, and frequent blocking.
- **A paid scraping service (e.g. Apify)**: rejected because it costs per run and only shifts the terms risk onto a vendor without removing it.
