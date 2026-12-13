from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats


# Format statistical p-values
def format_p_value(p):
    if p < 0.001:
        return "< 0.001"
    return f"{p:.4f}"

# Project directory and folder paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"

# Create results folder if it does not exist
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Load the five required datasets
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
reviews = pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv")
items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")
customers = pd.read_csv(DATA_DIR / "olist_customers_dataset.csv")
sellers = pd.read_csv(DATA_DIR / "olist_sellers_dataset.csv")


print("Orders:", orders.shape)
print("Reviews:", reviews.shape)
print("Items:", items.shape)
print("Customers:", customers.shape)
print("Sellers:", sellers.shape)

# ===== Data validation =====

assert orders["order_id"].is_unique, "Duplicate order IDs found."
assert customers["customer_id"].is_unique, "Duplicate customer IDs found."
assert sellers["seller_id"].is_unique, "Duplicate seller IDs found."

assert reviews["review_score"].between(1, 5).all(), \
    "Invalid review scores found."

assert items["price"].ge(0).all(), \
    "Invalid product prices found."

assert items["freight_value"].ge(0).all(), \
    "Invalid shipping costs found."

print("\nData validation checks passed.")

# ==== Combine the files ====

# Turn date text into real dates
for col in ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

# Keep one review per order (a few orders have more than one)
reviews = reviews.sort_values("review_creation_date").drop_duplicates("order_id", keep="last")

# Make items one row per order: total price, total shipping, and the seller
items_per_order = items.groupby("order_id").agg(
    price=("price", "sum"),
    freight_value=("freight_value", "sum"),
    seller_id=("seller_id", "first"),
).reset_index()

# Join everything together
df = (orders
      .merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
      .merge(items_per_order, on="order_id", how="inner")
      .merge(customers[["customer_id", "customer_state"]], on="customer_id", how="left")
      .merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left"))

print("\nCombined table:", df.shape)
print(df.head())

# ===== Clean the data and create new variables =====

# Keep only delivered orders with all the information we need
df = df[df["order_status"] == "delivered"]
df = df.dropna(subset=["order_delivered_customer_date", "order_estimated_delivery_date",
                       "review_score", "customer_state", "seller_state"])

# New variable 1: Delivery Days (purchase date to arrival date)
df["delivery_days"] = (df["order_delivered_customer_date"] - df["order_purchase_timestamp"]).dt.days

# New variable 2: Late Delivery (1 = arrived after the promised date, 0 = on time or early)
df["late_delivery"] = (df["order_delivered_customer_date"].dt.normalize()
                       > df["order_estimated_delivery_date"].dt.normalize()).astype(int)

# New variable 3: Same-State Shipment (1 = seller and customer in same state, 0 = different)
df["same_state"] = (df["customer_state"] == df["seller_state"]).astype(int)

# Remove any impossible rows (negative delivery time)
df = df[df["delivery_days"] >= 0]

# ===== Post-cleaning validation =====

required_columns = [
    "order_id",
    "review_score",
    "delivery_days",
    "price",
    "freight_value",
    "late_delivery",
    "same_state"
]

assert not df.empty, "Cleaned dataset is empty."
assert df["order_id"].is_unique, "Duplicate orders found."
assert df[required_columns].isna().sum().sum() == 0, \
    "Missing values found in analysis columns."

assert df["delivery_days"].ge(0).all(), \
    "Negative delivery times found."

assert df["late_delivery"].isin([0, 1]).all()
assert df["same_state"].isin([0, 1]).all()

print("\nPost-cleaning validation passed.")


print("\nOrders after cleaning:", len(df))
print("Percent delivered late:", round(df["late_delivery"].mean() * 100, 1), "%")
print("Percent shipped within the same state:", round(df["same_state"].mean() * 100, 1), "%")
print("Average delivery days:", round(df["delivery_days"].mean(), 1))

# ===== Descriptive statistics =====

print("\n===== DESCRIPTIVE STATISTICS =====")
desc = df[["review_score", "delivery_days", "price", "freight_value"]].describe().round(2)
print(desc)

print("\nReview score distribution (% of orders):")
print((df["review_score"].value_counts(normalize=True).sort_index() * 100).round(1))

print("\nNumber of sellers:", df["seller_id"].nunique())
print("Number of customer states:", df["customer_state"].nunique())

# ===== H1 - t-test =====
# Do late orders get lower ratings than on-time orders?

late = df[df["late_delivery"] == 1]["review_score"]
on_time = df[df["late_delivery"] == 0]["review_score"]
t_stat, t_p = stats.ttest_ind(late, on_time, equal_var=False)

print("\n===== H1: t-test (Late vs. On-time ratings) =====")
print("On-time orders: n =", len(on_time), "| average rating =", round(on_time.mean(), 2), "| SD =", round(on_time.std(), 2))
print("Late orders:    n =", len(late), "| average rating =", round(late.mean(), 2), "| SD =", round(late.std(), 2))
print("Difference:", round(on_time.mean() - late.mean(), 2), "stars")
print("t =", round(t_stat, 2), "| p-value:", format_p_value(t_p))

# ===== H2 - Chi-square test =====
# Are orders shipped from another state late more often?

table = pd.crosstab(df["same_state"].map({1: "Same state", 0: "Different state"}),
                    df["late_delivery"].map({1: "Late", 0: "On time"}))
chi2, chi_p, chi_dof, expected = stats.chi2_contingency(table)
late_rates = (df.groupby("same_state")["late_delivery"].mean() * 100).round(1)

print("\n===== H2: Chi-square (Same state vs. Late delivery) =====")
print(table)
print("\nLate rate, different state:", late_rates.get(0), "%")
print("Late rate, same state:     ", late_rates.get(1), "%")
print("Chi-square =", round(chi2, 2), "| df =", chi_dof, "| p-value:", format_p_value(chi_p))

# ===== H3 - Multiple regression =====
# Does delivery time predict ratings, controlling for price and shipping cost?

X_vars = ["delivery_days", "price", "freight_value"]
X = np.column_stack([np.ones(len(df))] + [df[v].to_numpy(dtype=float) for v in X_vars])
y = df["review_score"].to_numpy(dtype=float)
n, k = X.shape

coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X @ coef
sigma2 = (resid @ resid) / (n - k)
se = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))
t_vals = coef / se
p_vals = 2 * stats.t.sf(np.abs(t_vals), n - k)
r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
f_stat = (r2 / (k - 1)) / ((1 - r2) / (n - k))
f_p = stats.f.sf(f_stat, k - 1, n - k)

reg_table = pd.DataFrame({
    "Coefficient": coef.round(4),
    "Std. Error": se.round(4),
    "t": t_vals.round(2),
    "p-value": [format_p_value(p) for p in p_vals],
}, index=["Intercept"] + X_vars)

print("\n===== H3: Regression (review_score ~ delivery_days + price + freight_value) =====")
print(reg_table)
print("R-squared =", round(r2, 4), "| F =", round(f_stat, 2), "| p-value:", format_p_value(f_p), "| n =", n)

# ===== Save results for Excel =====


# ===== Export analysis results =====

# Table 1: Descriptive statistics
desc.to_csv(RESULTS_DIR / "1_descriptive_stats.csv")

# Table 2: Review score distribution
(df["review_score"].value_counts(normalize=True)
 .sort_index() * 100).round(1).to_csv(
    RESULTS_DIR / "2_review_distribution.csv"
)

# Table 3: Welch's t-test group statistics
h1_table = df.groupby(
    df["late_delivery"].map({1: "Late", 0: "On time"})
)["review_score"].agg(["count", "mean", "std"]).round(2)

h1_table.to_csv(RESULTS_DIR / "3_h1_ttest.csv")

# Table 4: Chi-square counts and late delivery rates
h2_table = table.copy()
h2_table["Late rate (%)"] = (
    h2_table["Late"] / h2_table.sum(axis=1) * 100
).round(1)

h2_table.to_csv(RESULTS_DIR / "4_h2_chisquare.csv")

# Table 5: Multiple regression results
reg_table.to_csv(RESULTS_DIR / "5_h3_regression.csv")

# Table 6: Average rating by delivery days (0–40 days)
rating_by_days = (
    df[df["delivery_days"] <= 40]
    .groupby("delivery_days")["review_score"]
    .mean()
    .round(2)
)

rating_by_days.to_csv(
    RESULTS_DIR / "6_rating_by_delivery_days.csv"
)

print("\nAll result files saved in:", RESULTS_DIR)
