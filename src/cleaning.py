"""
Reusable data-quality audit + cleaning for the UCI Online Retail II dataset.

Public API
----------
audit_quality(raw)         -> DataFrame  (six-dimension audit of the RAW data)
clean_retail(raw, salt)    -> (tables: dict[str, DataFrame], log: DataFrame)

`clean_retail` is deterministic and returns a *cleaning log* with one row per
rule: how many rows it touched, what was done, and why.
"""
from __future__ import annotations

import hashlib
import hmac
import re

import numpy as np
import pandas as pd

# Stock codes that are services / accounting entries, not merchandise ----------
SERVICE_CODES = {
    "POST": "Postage", "DOT": "Dotcom postage", "M": "Manual entry",
    "D": "Discount", "S": "Samples", "B": "Adjust bad debt",
    "C2": "Carriage", "CRUK": "CRUK commission", "BANK CHARGES": "Bank charges",
    "ADJUST": "Manual adjustment", "ADJUST2": "Manual adjustment",
    "AMAZONFEE": "Amazon fee", "TEST001": "Test entry", "TEST002": "Test entry",
}
GIFT_VOUCHER = re.compile(r"^GIFT_", re.I)

COUNTRY_FIX = {"EIRE": "Ireland", "RSA": "South Africa", "USA": "United States"}

# Rule-based product families (first match wins). Online Retail II has no
# category field, so families are inferred from description keywords.
FAMILY_RULES = [
    ("Seasonal & Christmas", r"CHRISTMAS|XMAS|SANTA|REINDEER|ADVENT|SNOWMAN|EASTER|HALLOWEEN|TINSEL|WREATH|STOCKING|BAUBLE|SNOWFLAKE|ANGEL|NATIVITY"),
    ("Stationery, wrap & cards", r"WRAP|RIBBON|CARD|TAG\b|STICKER|NOTEBOOK|PENCIL|\bPEN\b|ENVELOPE|PAPER|BOOK|STAMP|CALENDAR|DIARY|ERASER|RUBBER|GIFT BAG|BUNTING"),
    ("Candles & fragrance", r"CANDLE|T-LIGHT|TLIGHT|TEALIGHT|TEA LIGHT|LANTERN|INCENSE|OIL BURNER|FRAGRANCE|POTPOURRI"),
    ("Kitchen & dining", r"MUG|\bCUP|TEAPOT|PLATE|BOWL|CAKE|MUFFIN|SPOON|KNIFE|FORK|COASTER|APRON|\bJUG\b|\bTEA\b|COFFEE|BISCUIT|BAKING|COOK|KITCHEN|LUNCH|BOTTLE|GLASS|TUMBLER|NAPKIN|PLACEMAT|CUTLERY|PICNIC|PANTRY|\bJAM\b|TRAY|SPICE|EGG\b|JELLY|DINER|TIN\b"),
    ("Storage, bags & boxes", r"\bBAG\b|BASKET|\bBOX\b|STORAGE|TRUNK|CRATE|HAMPER|TOTE|PURSE|CASE\b|JAR\b|DRAWER|CHEST|ORGANI[SZ]ER|SUITCASE"),
    ("Toys, games & party", r"TOY|GAME|PUZZLE|DOLL|PARTY|BALLOON|BUBBLE|PLAYING|CHILDREN|KIDS|SKITTLES|DOMINO|YOYO|MARBLES|PIRATE|FAIRY|DINOSAUR|SPACEBOY|SPACE BOY|TEDDY|DOG|CAT\b"),
    ("Jewellery & accessories", r"NECKLACE|BRACELET|EARRING|\bRING\b|JEWEL|BROOCH|HAIR|SCARF|UMBRELLA|BEAD|CHARM|SUNGLASS|WALLET|KEYRING|KEY RING|\bFAN\b|BANGLE|PENDANT"),
    ("Garden & outdoor", r"GARDEN|WATERING|BIRDHOUSE|BIRD FEEDER|SEED|PLANTER|\bPOT\b|TROWEL|OUTDOOR|WINDMILL|PARASOL|BARBECUE|GNOME|WELLINGTON|HERB"),
    ("Home decor & gifts", r"CUSHION|FRAME|MIRROR|CLOCK|DOORMAT|DOOR|SIGN\b|HOOK|HANGER|HANGING|WALL|CURTAIN|LAMP|LIGHT|GARLAND|FLOWER|VASE|PLANT|HEART|WOODEN|BIRD|ORNAMENT|DECORATION|SHELF|CHIME|PLAQUE|POSTER|BLANKET|THROW|BED\b|HOT WATER|BATHROOM|TOWEL|SOAP|VINTAGE|RETROSPOT|SIGN"),
]
_FAMILY_COMPILED = [(n, re.compile(p)) for n, p in FAMILY_RULES]


def assign_product_family(desc: str) -> str:
    for name, rx in _FAMILY_COMPILED:
        if rx.search(desc):
            return name
    return "Other"


def pseudonymise(ids: pd.Series, salt: str) -> pd.Series:
    """HMAC-SHA256(salt, customer_id) -> 10 hex chars; NaN stays NaN."""
    def h(x):
        if pd.isna(x):
            return np.nan
        return "C" + hmac.new(salt.encode(), str(int(x)).encode(), hashlib.sha256).hexdigest()[:10]
    uniq = {v: h(v) for v in ids.dropna().unique()}
    return ids.map(uniq)


def load_raw(path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path, encoding="utf-8", dtype={"Invoice": str, "StockCode": str})
    except UnicodeDecodeError:          # Kaggle copy of the CSV is latin-1 encoded
        df = pd.read_csv(path, encoding="latin1", dtype={"Invoice": str, "StockCode": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


# ------------------------------------------------------------------ AUDIT ----
def audit_quality(raw: pd.DataFrame) -> pd.DataFrame:
    """Audit RAW data against six dimensions. One row per check."""
    n = len(raw)
    rows = []

    def add(dim, check, count, note):
        rows.append({"dimension": dim, "check": check, "rows_affected": int(count),
                     "pct_of_rows": round(100 * count / n, 3), "finding": note})

    desc = raw["Description"]
    inv = raw["Invoice"].astype(str)
    is_c = inv.str.startswith("C")
    # 1 Completeness
    add("Completeness", "Missing Customer ID", raw["Customer ID"].isna().sum(),
        "Guest / unregistered checkouts; usable for product & country analysis, not customer analysis")
    add("Completeness", "Missing Description", desc.isna().sum(),
        "Mostly zero-price stock adjustments; recoverable via StockCode lookup where a code has other descriptions")
    # 2 Validity
    add("Validity", "Price <= 0", (raw["Price"] <= 0).sum(), "Free items, stock write-offs and bad-debt adjustments")
    add("Validity", "Quantity <= 0 on a non-cancellation invoice", ((raw["Quantity"] <= 0) & ~is_c).sum(),
        "Damaged/lost stock entries ('damages', 'check') - not customer sales")
    add("Validity", "Non-merchandise stock codes (postage, fees, manual, discounts, vouchers)",
        (raw["StockCode"].str.upper().isin(SERVICE_CODES) | raw["StockCode"].str.match(GIFT_VOUCHER)).sum(),
        "Service / accounting lines mixed into product lines; would distort product mix")
    add("Validity", "Invoice number not 6 digits (excluding C-prefix cancellations)",
        (~inv.str.match(r"^C?\d{6}$")).sum(), "'A' invoices are accounting bad-debt adjustments")
    # 3 Accuracy / plausibility
    q99 = raw["Quantity"].abs().quantile(0.999)
    add("Accuracy", f"|Quantity| above 99.9th percentile ({q99:.0f})", (raw["Quantity"].abs() > q99).sum(),
        "Includes a 80,995-unit order cancelled the same day -> gross/return reported separately so it nets to zero")
    add("Accuracy", "Unit price above 99.9th percentile", (raw["Price"] > raw["Price"].quantile(0.999)).sum(),
        "Mostly postage/manual/Amazon-fee lines, not merchandise")
    # 4 Consistency
    multi = (raw.dropna(subset=["Description"]).assign(d=lambda d: d["Description"].str.strip().str.upper())
             .groupby("StockCode")["d"].nunique())
    add("Consistency", "StockCodes with >1 description (after trimming/upper-casing)", (multi > 1).sum(),
        "Same product recorded under several wordings; canonical description = most frequent")
    add("Consistency", "Descriptions with leading/trailing whitespace", (desc.dropna() != desc.dropna().str.strip()).sum(),
        "Trimmed")
    add("Consistency", "Non-standard country labels (EIRE, RSA, Unspecified, European Community)",
        raw["Country"].isin(["EIRE", "RSA", "Unspecified", "European Community"]).sum(),
        "EIRE->Ireland, RSA->South Africa; 'Unspecified'/'European Community' kept and flagged (not mappable)")
    # 5 Uniqueness
    add("Uniqueness", "Exact duplicate rows", raw.duplicated().sum(),
        "Removed (risk: a few may be genuine repeat scans; impact < 3% of lines)")
    # 6 Timeliness
    add("Timeliness", "Rows in partial final month (Dec-2011, ends 9 Dec)",
        (raw["InvoiceDate"] >= "2011-12-01").sum(), "Excluded from year-on-year comparisons; shown but flagged in trends")
    add("Timeliness", "Data currency (last transaction 2011-12-09)", 0,
        "Data are >14 years old: use for method and structural patterns, not for current-day sizing")
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ CLEAN ----
def clean_retail(raw: pd.DataFrame, salt: str = "dev-salt") -> tuple[dict, pd.DataFrame]:
    """
    Clean raw Online Retail II lines.

    Returns
    -------
    tables : dict of DataFrames
        sales_lines    one row per invoice line of merchandise sold
        return_lines   one row per cancelled/returned merchandise line (negative qty/value)
        service_lines  postage, fees, manual & other non-merchandise lines
        rejected_lines invalid lines removed from analysis (kept for audit)
        reversed_lines order/cancellation pairs that cancel out (data-entry corrections)
    log : DataFrame
        One row per cleaning rule: rows_before, rows_affected, rows_after, action, rationale.
    """
    log: list[dict] = []

    def record(step, dimension, rule, before, affected, after, action, why):
        log.append(dict(step=step, dimension=dimension, rule=rule, rows_before=int(before),
                        rows_affected=int(affected), rows_after=int(after), action=action, rationale=why))

    df = raw.copy()
    n0 = len(df)

    # 1. Standardise text & names ------------------------------------------------
    df.columns = ["invoice", "stock_code", "description", "quantity", "invoice_ts", "unit_price", "customer_id", "country"]
    trimmed = (df["description"].notna() & (df["description"] != df["description"].str.strip())).sum()
    df["stock_code"] = df["stock_code"].str.strip().str.upper()
    df["description"] = (df["description"].str.strip().str.upper().str.replace(r"\s+", " ", regex=True))
    df["country"] = df["country"].str.strip()
    record(1, "Consistency", "Trim whitespace, upper-case codes/descriptions, collapse spaces", n0, trimmed, len(df),
           "standardised", "Prevents the same product/code appearing as several values")

    # 2. Exact duplicates --------------------------------------------------------
    before = len(df)
    dup_mask = raw.duplicated().to_numpy()
    df = df.loc[~dup_mask].copy()
    record(2, "Uniqueness", "Drop exact duplicate rows (all 8 raw columns identical)", before, dup_mask.sum(), len(df),
           "removed", "Repeated system exports of the same line; would double-count revenue")

    # 3. Country harmonisation ----------------------------------------------------
    fixed = df["country"].isin(COUNTRY_FIX).sum()
    df["country"] = df["country"].replace(COUNTRY_FIX)
    record(3, "Consistency", "Harmonise country labels (EIRE->Ireland, RSA->South Africa)", len(df), fixed, len(df),
           "recoded", "Readable, standard names for the dashboard")

    # 4. Service / non-merchandise lines ------------------------------------------
    before = len(df)
    is_service = df["stock_code"].isin(SERVICE_CODES) | df["stock_code"].str.match(GIFT_VOUCHER)
    service = df.loc[is_service].copy()
    service["service_type"] = service["stock_code"].map(SERVICE_CODES).fillna("Gift voucher")
    df = df.loc[~is_service].copy()
    record(4, "Validity", "Route service codes (POST, DOT, M, D, S, B, C2, BANK CHARGES, ADJUST, AMAZONFEE, gift vouchers...) to service_lines",
           before, is_service.sum(), len(df), "moved", "Not merchandise: excluded from product mix & merchandise revenue, kept for audit")

    # 5. Cancellations -> returns ---------------------------------------------------
    before = len(df)
    is_cancel = df["invoice"].str.startswith("C")
    returns = df.loc[is_cancel].copy()
    df = df.loc[~is_cancel].copy()
    record(5, "Validity", "Route cancellation invoices (prefix 'C') to return_lines", before, is_cancel.sum(), len(df),
           "moved", "Returns/cancellations analysed separately so gross, returns and net revenue are all reportable")

    # 6. Invalid price / quantity on sales invoices ----------------------------------
    before = len(df)
    bad = (df["unit_price"] <= 0) | (df["quantity"] <= 0)
    rejected = df.loc[bad].copy()
    rejected["reject_reason"] = np.where(rejected["unit_price"] <= 0, "price<=0", "quantity<=0")
    df = df.loc[~bad].copy()
    record(6, "Validity", "Reject lines with price <= 0 or quantity <= 0 on non-cancellation invoices", before, bad.sum(), len(df),
           "removed", "Stock write-offs ('damages', 'check'), free items and adjustments - not customer purchases")
    # same rule for returns (positive qty on a C invoice is not a return)
    rb = (returns["quantity"] >= 0) | (returns["unit_price"] <= 0)
    rej_r = returns.loc[rb].copy(); rej_r["reject_reason"] = "invalid cancellation line"
    n_ret_before = len(returns)
    rejected = pd.concat([rejected, rej_r]); returns = returns.loc[~rb].copy()
    record(6, "Validity", "Reject cancellation lines with quantity >= 0 or price <= 0", n_ret_before, rb.sum(), len(returns),
           "removed", "Not a valid return")


    # 7. Reversed orders (order + cancellation of identical qty, same customer & product, <= 24h apart) ----
    before = len(df)
    s_ = df.loc[df["customer_id"].notna()].reset_index().rename(columns={"index": "idx_s"})
    r_ = returns.loc[returns["customer_id"].notna()].reset_index().rename(columns={"index": "idx_r"})
    s_["abs_q"] = s_["quantity"]; r_["abs_q"] = -r_["quantity"]
    m = s_.merge(r_, on=["customer_id", "stock_code", "abs_q"], suffixes=("_s", "_r"))
    gap = (m["invoice_ts_r"] - m["invoice_ts_s"]).dt.total_seconds()
    m = m.loc[(gap >= 0) & (gap <= 86400)].assign(gap=gap)
    m = m.sort_values("gap").drop_duplicates("idx_r").drop_duplicates("idx_s")
    rev_s = df.loc[m["idx_s"]].copy(); rev_s["side"] = "order"
    rev_r = returns.loc[m["idx_r"]].copy(); rev_r["side"] = "cancellation"
    reversed_ = pd.concat([rev_s, rev_r])
    df = df.drop(index=m["idx_s"]); returns = returns.drop(index=m["idx_r"])
    record(7, "Accuracy", "Net out reversed orders: order + cancellation, same customer/product/quantity, within 24h -> reversed_lines",
           before + len(returns) + len(m), 2 * len(m), len(df) + len(returns), "moved",
           "Data-entry corrections (e.g. an 80,995-unit order cancelled 12 minutes later) are not real demand or real returns; netting avoids inflating gross revenue AND the return rate")

    # 8. Description recovery ----------------------------------------------------------
    allm = pd.concat([df, returns])
    canon = (allm.dropna(subset=["description"]).groupby("stock_code")["description"]
             .agg(lambda s: s.value_counts().idxmax()))
    miss_before = df["description"].isna().sum() + returns["description"].isna().sum()
    changed = 0
    for t in (df, returns):
        new = t["stock_code"].map(canon)
        changed += (t["description"] != new).sum()
        t["description"] = new.fillna("UNKNOWN PRODUCT")
    record(8, "Consistency", "Canonical description per StockCode = most frequent wording; fill missing from lookup",
           len(df) + len(returns), changed, len(df) + len(returns), "recoded",
           f"{miss_before} missing descriptions; multiple wordings per code unified")

    # 9. Derived fields -------------------------------------------------------------------
    for t in (df, returns):
        t["line_total"] = (t["quantity"] * t["unit_price"]).round(2)
        t["invoice_date"] = t["invoice_ts"].dt.strftime("%Y-%m-%d")
        t["year_month"] = t["invoice_ts"].dt.strftime("%Y-%m")
        t["product_family"] = t["description"].map(assign_product_family)
    service["line_total"] = (service["quantity"] * service["unit_price"]).round(2)
    service["invoice_date"] = service["invoice_ts"].dt.strftime("%Y-%m-%d")
    record(9, "Accuracy", "Derive line_total, invoice_date, year_month, product_family (keyword rules)", len(df), len(df), len(df),
           "derived", "Enables revenue & product-mix analysis; family is an inferred label (see limitations)")

    # 10. Outlier flag (flag, don't delete) ----------------------------------------------------
    thr = df["quantity"].quantile(0.999)
    df["is_qty_outlier"] = (df["quantity"] > thr).astype(int)
    returns["is_qty_outlier"] = (returns["quantity"].abs() > thr).astype(int)
    record(10, "Accuracy", f"Flag quantity > 99.9th percentile ({thr:.0f}) as is_qty_outlier", len(df), df["is_qty_outlier"].sum(), len(df),
           "flagged", "Kept: legitimate wholesale bulk buys; huge cancelled orders net out because returns are tracked")

    # 11. Customer pseudonymisation + guest flag ----------------------------------------------
    for t in (df, returns, service):
        t["customer_key"] = pseudonymise(t["customer_id"], salt)
        t["has_customer"] = t["customer_key"].notna().astype(int)
        t.drop(columns=["customer_id"], inplace=True)
    rejected = rejected.drop(columns=["customer_id"])
    reversed_["customer_key"] = pseudonymise(reversed_["customer_id"], salt)
    record(11, "Privacy", "Replace Customer ID with salted HMAC-SHA256 pseudonym; drop raw ID; flag guest lines", len(df),
           df["customer_key"].notna().sum(), len(df), "pseudonymised",
           "Raw IDs never leave the cleaning step (Section 3.23: data minimisation + pseudonymisation)")

    keep = ["invoice", "stock_code", "description", "product_family", "quantity", "unit_price", "line_total",
            "invoice_ts", "invoice_date", "year_month", "customer_key", "has_customer", "country", "is_qty_outlier"]
    tables = {
        "sales_lines": df[keep].reset_index(drop=True),
        "return_lines": returns[keep].reset_index(drop=True),
        "service_lines": service[["invoice", "stock_code", "service_type", "quantity", "unit_price", "line_total",
                                  "invoice_date", "country", "customer_key", "has_customer"]].reset_index(drop=True),
        "reversed_lines": reversed_[["invoice", "stock_code", "description", "side", "quantity", "unit_price", "invoice_ts", "country", "customer_key"]].reset_index(drop=True),
        "rejected_lines": rejected[["invoice", "stock_code", "description", "quantity", "unit_price", "invoice_ts", "country", "reject_reason"]].reset_index(drop=True),
    }
    log_df = pd.DataFrame(log)
    # reconciliation: every raw row is accounted for
    acc = len(tables["sales_lines"]) + len(tables["return_lines"]) + len(tables["service_lines"]) + len(tables["rejected_lines"]) + len(tables["reversed_lines"]) + int(dup_mask.sum())
    assert acc == n0, f"Row reconciliation failed: {acc} != {n0}"
    log_df.loc[len(log_df)] = dict(step=12, dimension="Reconciliation", rule="sales+returns+service+rejected+reversed+duplicates = raw rows",
                                  rows_before=n0, rows_affected=acc, rows_after=acc, action="verified",
                                  rationale="Every raw row is accounted for; nothing silently lost")
    return tables, log_df
