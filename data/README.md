# Data source, access, and privacy

## Source and retrieval

- **Dataset:** Online Retail II, invoice-line transaction data from a UK
  online retailer, 1 December 2009–9 December 2011.
- **Citation:** Chen, D. (2012). *Online Retail II*. UCI Machine Learning
  Repository. <https://doi.org/10.24432/C5CG6D>.
- **Source page:** <https://archive.ics.uci.edu/dataset/502/online+retail+ii>.
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0);
  attribution is required when sharing or adapting the data.
- **Date accessed:** 8 December 2026.
- **Raw-file size:** The supplied CSV is approximately 95 MB, over the 50 MB
  repository limit, and contains raw customer identifiers. It is intentionally
  not committed.

To retrieve the official UCI workbook and create the CSV locally, run:

```bash
python src/step0_get_data.py
```

The script downloads the UCI archive if no local source file exists, then
converts the workbook to `data/raw/online_retail_II.csv`. Alternatively, place
the supplied CSV at that exact path. Raw files and `data/processed/retail.db`
are git-ignored; `python run_all.py` regenerates the processed database and
aggregate outputs.

## Ethics and Privacy Statement

**Personal or sensitive fields.** `Customer ID` is a pseudonymous customer
identifier and is treated as personal data because the retailer could link it
to a person or business. `InvoiceDate` and `Country` are quasi-identifiers;
combined with purchase history, they can reveal behavioural patterns or enable
linkage. Invoice numbers may also be linkable transaction references. The
source contains no names, addresses, email addresses, payment credentials, or
special-category data.

**Minimisation and pseudonymisation.** The cleaning function replaces each
valid customer ID with a salted HMAC-SHA256 pseudonym and drops the raw ID
before SQLite loading or export. The salt is stored locally in the
git-ignored `.salt` file (or supplied through `RETAIL_SALT`); it must not be
published. Invoice-level references remain only in the local, git-ignored
database for analysis and are removed from the public dashboard data pack.

**Published outputs.** Published workbook and dashboard outputs contain
aggregates rather than customer-level records. Countries with fewer than ten
identified customers are pooled; the public order-level dashboard extract
contains no customer key or invoice number. RFM results are segment
aggregates. The raw CSV, SQLite database, and salt are excluded from Git. These
controls reduce linkage risk; they do not make the underlying transaction data
anonymous, so do not publish raw records or attempt to re-identify customers.

**Responsible use.** RFM segments describe historical purchasing behaviour;
they are not measures of a customer's personal worth or reliable predictions of
future behaviour. Any campaign must respect consent, applicable privacy law,
and opt-out requests, and should use a holdout group to measure incremental
impact.
