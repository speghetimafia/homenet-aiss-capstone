# M6 Dashboard Architecture Options

## Option A — Explicit dual-mode console (recommended starting point)

Keep the dependency-free static shell and add an explicit mode selector. The
offline client calls only offline routes; the operational client calls only
operational routes. Shared renderers consume normalized view models with a
mandatory source/provenance field. This is the smallest change and makes the
115-feature versus 18-feature boundary visible.

## Option B — Read-only composition facade

Add a server-side, read-only facade that returns separate `offline_demo` and
`operational` sections in one response. It can simplify the browser but must
define partial failure, freshness, pagination and source mixing rules. It must
not aggregate an offline fixture event into a live event count.

## Option C — Separate pages/apps

Deploy the offline research console and operational telemetry console as
separate pages with separate assets. This maximizes isolation and minimizes
route ambiguity, at the cost of duplicated navigation and styling.

## Option D — Framework rebuild

Introduce a typed SPA/build pipeline and component library. This may improve
testing and charting, but adds dependency, packaging, supply-chain and browser
compatibility scope without evidence that the current console cannot be
extended. Defer until the owner selects it explicitly.

## Decision inputs

The owner should choose based on whether a single presentation must show both
offline scoring and operational observation. Regardless of choice: no live
enforcement, no frozen-model coupling to unvalidated packets, and no change to
M5/RQ3 gates is implied.
