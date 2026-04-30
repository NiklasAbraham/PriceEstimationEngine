# PEE — Price Estimation Engine

**Price any consumer device, in real time.**

PEE is an AI-powered pricing intelligence platform for consumer electronics. You describe what you have in plain English; PEE queries live market data across multiple channels and returns a credible price distribution with a 90-day forward forecast.

---

## What it does

Type a natural-language description of a product — model, color, storage, condition, battery health, cycle count, carrier, repair history — and PEE:

1. **Parses and normalizes the input** into a structured Product Profile (auto-correcting informal terms to canonical names, e.g. "black" → "Black Titanium" for the iPhone 15 Pro).
2. **Identifies value drivers** — the specific attributes that materially move the price (battery health, cycle count, color, condition, carrier lock status, etc.).
3. **Flags missing details** that would improve accuracy (e.g. "Condition, Storage, Carrier, Carrier Lock, Applecare").
4. **Dispatches to live evidence channels** in parallel — selecting the right data sources for that product category.
5. **Fuses the results** from all channels into a single credible price estimate and 90-day forecast.

## Sample queries

- "iPhone 15 Pro 256GB Black Titanium, battery health 88%, unlocked, excellent condition, no repairs."
- "MacBook Pro 14-inch M2 Pro, 16GB RAM, 512GB SSD, silver, lightly used, minor corner scuff."
- "Sony A7 IV body only, shutter count 12000, very good condition, original box and battery included."

---

## Product Profile

From a single free-text query PEE extracts and normalizes a full set of attributes:

| Attribute | Example |
|---|---|
| Category | Smartphone |
| Product | Apple iPhone 15 Pro |
| Color | Black Titanium |
| Storage | 256 GB |
| Condition | Excellent |
| Battery Health | 81% |
| Cycle Count | 1000 |
| Carrier | AT&T |
| Carrier Lock | Unlocked |
| Repair History | No repair |

The auto-correction layer knows product-specific vocabularies. If you write "black" for an iPhone 15 Pro, it silently corrects to "Black Titanium" and surfaces a banner explaining why, so you always know what the engine priced.

---

## Pipeline stages

Every pricing request runs through a five-stage async pipeline. Each stage duration is tracked and surfaced in the admin panel.

| Stage | What happens |
|---|---|
| **Analyzing** | Input is parsed, structured, and the Product Profile is built (~12 s) |
| **Price Lookup** | Cached or near-real-time market data is pulled for the identified product (~8 s) |
| **Planning** | The engine decides which evidence channels are worth querying for this request (~3 s) |
| **Dispatching** | Sub-agents are launched in parallel to scrape and score each channel (~22 s) |
| **Fusing** | All channel results are reconciled into a final price distribution (bulk of total time) |

Requests are identified by a UUID, carry a region tag (e.g. US), and the full timeline (created / started / completed) is logged.

---

## Agent architecture

PEE is built on the **Kraken AI** agent orchestration platform. Pricing intelligence is delivered through a hierarchy of specialized agents:

### Liquidator (orchestrator)
A pure orchestrator with no direct tools. It follows the `urgent-liquidation-playbook` skill: per-market pricing, parallel marketplace scouting, bid strategy, then a human-in-the-loop (HITL) gated listing proposal. Useful for bulk liquidation scenarios — e.g. pricing a mixed-grade lot of 1000 iPhones across multiple auction markets simultaneously.

### pricing-analyst
Computes per-grade Fair Market Value (FMV) in USD. Supports bulk/wholesale scenarios (e.g. "1000× iPhone 15 Pro: 300 Grade A, 500 Grade B, 200 Grade C") and returns a mix-weighted blended FMV.

### marketplace-scout
Queries individual auction or resale markets and returns demand metrics:
- `activeBuyerCount` — number of active buyers for that SKU
- `weeklyVolume` — units moving per week
- `liquidityScore` — 0–100 score for how quickly inventory clears
- Notes on market-specific dynamics

Multiple scouts run in parallel (e.g. Dubai Private Auctions and NYC Private Auctions at the same time) to give regional price spread data.

---

## Data sources & integrations

PEE connects to marketplaces, e-commerce platforms, and data warehouses through the Kraken AI integrations layer. Data sources sync on a rolling schedule.

| Source | Type | Status |
|---|---|---|
| Amazon SP-API | Marketplace | Verified |
| eBay Listings | Marketplace | Community |
| Shopify | E-commerce | Verified |
| PostgreSQL | Database | Verified |
| Snowflake | Data Warehouse | Verified |
| Oracle Autonomous Database | Database (Direct MCP) | Verified |

New sources (e.g. Google BigQuery, Oracle Delta Share) can be added through the integrations marketplace, which supports Verified, Custom, and Community packages. MCP (Model Context Protocol) servers can also be wired in directly via HTTP or command.

---

## User-facing interface

The front end at **orakle.xyz** is minimal by design:

- A single text input — describe the product in plain English.
- A **"Price it"** button that triggers the pipeline.
- A real-time status indicator showing which pipeline stage is running ("Selecting evidence channels…").
- A **Product Profile** card that updates as the engine parses the query, showing auto-corrections and value drivers inline.
- A **Missing Details** warning that tells you which attributes to add to get a tighter estimate.
- A **Session history** sidebar that lists all queries from the current session with their status (Analyzing / Completed).

---

## Admin / backend panel

An internal dashboard (PEE Pricing Intelligence) provides full observability over the job queue:

- A paginated list of all pricing runs with their status (Completed / Error), product description, and timestamp.
- Per-run detail view showing pipeline stage durations, token consumption, and the full resolved Product Profile.
- Region tagging on every run.
- Aggregate metrics: total runs, success rate, average duration.

---

## Supported products

Currently focused on **consumer electronics**, with strongest coverage for:

- Smartphones (Apple iPhone, etc.)
- Laptops (MacBook Pro, etc.)
- Cameras (Sony A7 IV, etc.)
- Audio (Bose QC45, etc.)

Product-specific value drivers and attribute vocabularies are maintained per category so that condition descriptions, storage tiers, and cosmetic grades are priced consistently.
