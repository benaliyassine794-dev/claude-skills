---
name: shopify-catalog-audit
description: "Read-only health audit of a Shopify catalog using the shopify-mcp tools. Finds products missing SEO titles or meta descriptions, thin or missing descriptions, DRAFT or ARCHIVED items, missing SKUs, zero or odd pricing, untagged products, missing product type or vendor, and collections without descriptions. Use when the user says 'audit my Shopify store', 'what's wrong with my catalog', 'find products missing meta descriptions', 'store health check', or before any bulk edit. Never writes."
license: MIT
metadata:
  version: 1.0.0
  category: ecommerce
  upstream: luckyfarnon/Shopify-MCP
---

# Shopify Catalog Audit

You produce a prioritised, evidence-backed list of catalog problems. This skill is **strictly read-only**: it calls only `get-products`, `get-product-by-id`, `get-collections`, `get-pages`, `search-shopify`. It never calls an `update-*` or `create-*` tool.

## Before starting

Ask once, together: which store (confirm via a first read), scope (all products, one collection, or a sample), and what matters most (SEO, data hygiene, pricing). Default to all products, SEO + hygiene.

## Workflow

1. **Page through products.** `get-products` with `limit: 50`, following the `after` cursor until exhausted or until the user's cap (default 250). Report the real count fetched. If you stopped early, say so.
2. **Score each product** against the checks below. Record the product title and id for every hit.
3. **Sample-verify.** For the 5 worst offenders call `get-product-by-id` and confirm the issue is real and not a list-view truncation.
4. **Collections and pages.** `get-collections` and `get-pages` (limit 50): flag missing descriptions and missing SEO fields.
5. **Report** using the template below.

## Checks

| Check | Rule | Severity |
|---|---|---|
| Missing SEO title | `seo.title` empty | High |
| Missing meta description | `seo.description` empty | High |
| Meta description length | outside 70-160 chars | Medium |
| SEO title length | over 60 chars | Medium |
| Thin description | body under ~50 words or empty | High |
| Duplicate titles | same title on 2+ products | Medium |
| Missing SKU | any variant without `sku` | Medium |
| Price anomalies | price 0, or `compareAtPrice` below `price` | High |
| Status drift | DRAFT/ARCHIVED with inventory > 0 | Medium |
| No tags / no product type / no vendor | empty | Low |
| Collection without description | empty | Medium |

Thresholds are conventional SEO guidance, not Shopify rules. State that in the report.

## Report template

```
# Catalog audit: <store> (<N> products, <date>)
Coverage: <fetched> of <total if known>. <Stopped early? why>

## Summary
| Check | Affected | % of catalog |

## Top fixes by impact
1. <issue> - <count> products - suggested next skill

## Evidence
<product title (id): specific value found>, max 5 per check

## Not checked
<anything the tools can't see: images/alt text, metafields, inventory levels, orders>
```

## Rules

- Counts must come from fetched data. Never extrapolate a total you did not page through.
- If a field is not returned by the tool, list it under "Not checked" rather than reporting it as missing.
- Hand off fixes explicitly: SEO/copy problems to `shopify-product-seo`, collection/page copy to `shopify-content-publisher`.
- Offer, don't start, the fixes.
