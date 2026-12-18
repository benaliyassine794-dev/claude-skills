---
name: shopify-audit
description: "Run a read-only health audit of the connected Shopify store (SEO gaps, thin copy, price/SKU/status issues). Usage: /shopify-audit [collection or 'all'] [max products]"
---

# /shopify-audit

Invoke the `shopify-catalog-audit` skill.

```bash
/shopify-audit                 # all products, default cap 250
/shopify-audit all 100         # first 100 products
/shopify-audit "Summer Sale"   # one collection by title
```

Read-only. Ends with a ranked fix list and an offer to hand the top items to `shopify-product-seo`. If no Shopify tools respond, run `shopify-mcp-setup` first.
