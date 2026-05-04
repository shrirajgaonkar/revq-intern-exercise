# RevQ Take-Home

## 1. Cross-platform product identity

I separate product identity into two layers:
- `products`: canonical real-world product
- `platform_products`: Blinkit / Zepto / Instamart listing mapped to a canonical product

For this version, a product is matched on:
- normalized product name
- brand

Normalization lowercases the name, trims whitespace, and collapses repeated spaces. Platform-specific IDs, raw names, images, and categories stay in `platform_products` so the canonical product is not duplicated across platforms.

Assumptions:
- The sample data is all Yogabar unless the source says otherwise.
- Platform product IDs are stable within a platform.
- Same brand + normalized name is good enough for this slice.

What breaks this:
- `Choc` vs `Chocolate`
- `60 g` vs `60GM`
- `360g` vs `6 x 60g`
- single item vs multipack vs variety pack
- similar products like `21g Protein Bar` vs `20G Protein Bar`
- missing or misleading pack-size information

The next production step would be unit parsing, pack-size extraction, flavor-token normalization, and confidence-scored matching.

## 2. Component tree

```text
ProductPage
├── ProductHeader
├── PriceTable
├── AvailabilitySection
├── TimestampInfo
├── LoadingState
├── ErrorState
└── EmptyState
```

`ProductPage` owns the route and API fetch. The child components are pure display components with narrow props. This keeps data loading separate from rendering and makes each section easy to reason about: header, prices, availability, timestamps, and page states.

## 3. Where state lives

State lives only in `ProductPage`:
- fetched product data
- loading / success / error / empty status
- error message

This is the right boundary because `/product/:id` is the only route and `/api/product/:id` feeds the whole page. Child components do not store state or fetch data; they render the props they receive.

## 4. What's fragile or unfinished

- Matching is too simple: normalized name + brand will miss obvious cross-platform equivalents.
- Units and pack sizes are not fully parsed.
- Ambiguous matches are not confidence-scored or reviewable.
- Source timestamps should be preserved; current ingestion uses ingest time.
- The React app expects `/api/product/:id`; the API layer is not fully built.
- The ingestion script handles the provided JSON shapes, not arbitrary scrape drift.
- SQLite is acceptable for the exercise, but high-volume snapshots need partitioning, rollups, or a warehouse-style store.
- No retries, observability, auth, or admin tooling.

Main time tradeoff: I prioritized the schema shape and UI boundaries over fuzzy matching and production ingestion hardening.

## 5. Next 4 hours

First, improve product matching:
- parse units into grams
- extract pack size
- normalize flavor tokens
- store match confidence on `platform_products`

This is highest priority because bad identity matching makes price comparison and availability analytics unreliable.

Second, build the API layer for `/api/product/:id` backed by SQLite. It should return current price, MRP, discount, live pincode count, and last scrape time per platform.

Third, add a denormalized latest-metrics table. The product page should not scan raw snapshot tables every time it needs the current state.
