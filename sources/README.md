# Data source adapters

Implement each provider behind a strict adapter contract. Never convert API failure, missing locality-level data, or stale responses into an all-clear. Preserve source event time and local receipt time. Do not infer threat direction, distance, or time-to-impact.

The current repository intentionally does not guess undocumented endpoints or scrape private endpoints. Before enabling an adapter, verify the provider's current API documentation, terms, geographic granularity, and update cadence.