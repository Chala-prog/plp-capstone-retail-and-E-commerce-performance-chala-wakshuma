# Phase 2 - Prepare: Data Documentation and Ethics & Privacy Statement

## 1. Data source
| | |
|---|---|
| **Dataset** | Online Retail II |
| **Publisher** | UCI Machine Learning Repository - https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| **Citation** | Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D |
| **Copy analysed** | Kaggle-hosted CSV: https://www.kaggle.com/code/johnmantios/online-retail-ii-rfm-clustering-analysis/input (same data as UCI; MD5 b976b68a99a7131a981e285753b68bb6) |
| **Licence** | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| **Date accessed** | 7 December 2026 (copy supplied in `data/raw/`; update if you re-download) |
| **Coverage** | 1 Dec 2009 - 9 Dec 2011, UK-based non-store online retailer (giftware); many customers are wholesalers |
| **Size** | 1,067,371 invoice lines, 8 fields |

## 2. Fields and how they are used
| Raw field | Type | Used for | Personal / sensitive? | Treatment |
|---|---|---|---|---|
| `Invoice` | text (6 digits; `C` prefix = cancellation) | Order count, AOV, return routing | No (transaction number) | Kept in internal DB; **removed from published data pack** |
| `StockCode` | text | Product identity, service-line detection | No | Kept |
| `Description` | text | Product name, family inference | No (catalogue text) | Trimmed, upper-cased, canonicalised |
| `Quantity` | integer | Units, revenue | No | Kept |
| `InvoiceDate` | datetime | Time series, recency, seasonality | **Behavioural data - indirect identifier** when combined with customer + country | Kept internally; published only at month grain (data pack) or aggregated |
| `Price` | decimal (GBP) | Revenue | No | Kept |
| `Customer ID` | 5-digit number (22.8% missing) | Customer analysis, RFM | **Pseudonymous identifier** (personal data if linkable by the data owner) | **Replaced by salted HMAC-SHA256 pseudonym; raw ID dropped** at the cleaning step |
| `Country` | text | Regional analysis | Coarse location; low risk, but **small countries can single out a customer** | Harmonised; countries with < 10 customers pooled in published outputs |

**No names, addresses, emails, payment data, dates of birth or special-category data exist in the source.**

## 3. Grain of each table
| Table (SQLite `data/processed/retail.db`) | Grain - one row per... | Rows |
|---|---|---|
| *raw CSV* | invoice line (invoice x stock code x price) | 1,067,371 |
| `sales_lines` | cleaned merchandise sales line | 1,002,026 |
| `return_lines` | cleaned merchandise cancellation line (negative qty/value) | 16,584 |
| `service_lines` | non-merchandise line (postage, fees, manual, vouchers) | 5,799 |
| `rejected_lines` | invalid line removed from analysis (price <= 0, qty <= 0) | 5,965 |
| `reversed_lines` | order or cancellation that cancel each other (<= 24h, same customer/product/qty) | 2,662 |
| `invoices` | sales invoice | 39,393 |
| `customers` | pseudonymised registered customer | 5,851 |
| `products` | stock code | 4,735 |
| `rfm` | pseudonymised registered customer with R, F, M scores and segment | 5,851 |
| `cleaning_log`, `data_quality_audit` | cleaning rule / audit check | 13 / 14 |
| view `lines_all` | sales and return lines combined (`line_type`) | - |

Reconciliation: 1,002,026 + 16,584 + 5,799 + 5,965 + 2,662 + 34,335 duplicates = **1,067,371** raw rows.

## 4. Ethics and privacy statement (Section 3.23 applied)

**Purpose limitation.** The data are used only to answer the commercial questions in `01_project_brief.md`: growth, product mix, customer value and promotion targeting. No attempt is made to identify, profile or contact any individual.

**Classification.** (a) *Directly identifying* fields: none in the source. (b) *Pseudonymous identifier:* `Customer ID`. (c) *Quasi-identifiers:* `InvoiceDate` and `Country` in combination with `Customer ID` and purchase history. (d) *Sensitive / special-category:* none. Many customers are businesses, but sole traders cannot be ruled out, so the ID is treated as personal data.

**Data minimisation.** Only the eight source fields are loaded. Fields not needed for the questions are not derived.

**Pseudonymisation.** `Customer ID` is replaced with `"C" + first 10 hex characters of HMAC-SHA256(secret salt, ID)` in `clean_retail()`. The raw ID is dropped inside that function and never reaches SQLite, CSV exports or the Excel file. The salt is read from the `RETAIL_SALT` environment variable or a git-ignored `.salt` file, so a published repository cannot be used to reverse the pseudonyms by brute force (5-digit IDs would be trivial to reverse with an unsalted hash). Only a holder of the salt - the data owner - can regenerate the mapping to run an actual campaign. Aggregate results do not depend on the salt, so the work remains fully reproducible.

**Aggregation and small-cell suppression.** Published outputs (README, summary workbook, dashboard data pack, figures, presentation) contain aggregates only. Countries with fewer than 10 registered customers are pooled as *"Other international (<10 customers each)"*; the smallest published RFM segment contains 72 customers. Percent growth for small countries is shown with absolute £ change and a caution.

**Why published outputs cannot identify individuals.** (1) No customer-level rows are published: the Excel workbook and the dashboard data pack contain no customer key and no invoice number. (2) The order-level file in the data pack has only date, country group, segment label, units and value, with no linking identifier; countries too small to hide a customer are pooled. (3) Pseudonyms in the (git-ignored) database are salted and the salt is not published. (4) The raw files are git-ignored and the repository contains scripts and aggregates only.

**Residual risk and mitigations.** A reader who already holds a customer's full purchase history could in theory match an order to a date, value and country; this is mitigated by the absence of any customer key and by pooling of small countries. Re-identification attempts are out of scope and would breach this statement and the CC BY 4.0 attribution terms' spirit of fair use.

**Fairness and responsible use of segments.** RFM labels describe past behaviour, not worth as a person or business. Recommended actions avoid discriminatory treatment: low-value segments get lower-cost contact, not exclusion from service. Any real marketing contact must respect consent and opt-out (UK GDPR / PECR). Segment-based discounts should be tested with a hold-out group so effects are measured rather than assumed.

**Security and retention.** The database and salt stay on the analyst's machine (git-ignored). The data are historic (2009-2011); no live personal data are processed.

**Transparency.** All cleaning decisions are logged in `outputs/tables/cleaning_log.csv`; limitations are stated in the executive summary and README.
