 # ISM2411 Lab 14 
# Name: Tony Wiley

# Self-Assessment

# 1. Which call (drop, fill, or flag) feels most ambiguous?
# Filling feels the most unclear. Using the mean for missing quantities keeps the
# rows, but it makes up a number that may not be real. Before doing that on real
# data I'd want to know why the values are missing, and whether a manager would
# rather have the rows dropped than estimated.

# 2. Would someone new understand my comments?
# Yes. Each step has a comment that says why I made that choice, not just what
# the code does, like why order_id rows get dropped but quantities get filled.

# 3. What did describe() show that I didn't expect?
#The max quantity_sold was 9,999, which is a fake placeholder and not a real order.
# It was pulling the average way up. I also didn't expect negative revenue at
# first, but those turned out to be returns, so they stay in the data.

import pandas as pd

#  Exercise 1
print("=== Exercise 1: Inspect ===")
df = pd.read_csv("data/messy_sales.csv")
df.info()
print(df.isnull().sum())
print("\nPercent missing per column:")
print((df.isnull().mean() * 100).round(1))

# Data quality issues I found:
# 1. Order Date is stored as text (object/str), not a date, so you can't sort or
#    group by month until it is converted.
# 2. Unit Price is text, not a number, because the values have "$" and "," in
#    them (like "$1,299.00"), so you can't do math on it yet.
# 3. Several columns have missing values (non-null counts are below the total
#    rows), including Order ID and Order Date, which every order needs.
# 4. Quantity Sold shows as float instead of int because of the missing values.

# Exercise 2 
print("\n=== Exercise 2: Standardize column names ===")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print(df.columns.tolist())

#  Exercise 3
print("\n=== Exercise 3: Handle missing values ===")
print("Shape before:", df.shape)

# Drop rows missing order_id or order_date. Without an ID or a date we can't
# tell which order it was or when it happened, so the row can't be trusted.
df = df.dropna(subset=["order_id", "order_date"])

# Fill missing quantity_sold with the column mean (rounded to a whole number).
# Only a few are missing, so the mean is a fair guess and we keep the rest of
# the order's data instead of throwing the whole row away.
# The mean leaves out the 9,999 placeholder rows, since those fake values
# would push the average way too high (they get dropped in Exercise 6).
qty_mean = df.loc[df["quantity_sold"] != 9999, "quantity_sold"].mean()
df["quantity_sold"] = df["quantity_sold"].fillna(round(qty_mean))

# Fill missing text columns with "Unknown". We can't guess a region or customer,
# but the sale still happened, so we keep the row and label the gap.
for col in ["product_category", "region", "customer_id"]:
    df[col] = df[col].fillna("Unknown")

print("Shape after:", df.shape)
print(df.isnull().sum())

#  Exercise 4
print("\n=== Exercise 4: Fix types ===")
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("Dates that became NaT:", df["order_date"].isna().sum())
# These NaT rows are kept. The rest of the order (price, quantity) is still good,
# and the date was just typed in a different format or as junk like "TBD".

# Strip "$" and "," so "$1,299.00" becomes 1299.0 and "-$45.00" becomes -45.0.
df["unit_price"] = (
    df["unit_price"].astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
    .astype(float)
)
# Fill any missing prices with the mean now that the column is a number.
# Without a price we can't compute revenue, and the mean is a fair estimate.
df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean()).round(2)

df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)

#  Exercise 5
print("\n=== Exercise 5: Check duplicates ===")
print("Duplicate rows:", df.duplicated().sum())
# Duplicate rows are the same order entered twice, which would double count sales.
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)

# Exercise 6: 
print("\n=== Exercise 6: Describe ===")
print(df.describe())

# Suspicious stats:
# 1. quantity_sold has a max of 9,999. No real order is that big. It's a
#    placeholder someone typed in when they didn't know the quantity. It also
#    pulls the mean way above the median (50%).
# 2. unit_price and revenue have negative minimums. These are returns, money
#    paid back to customers, so they are real and should stay.
# 3. revenue's max is very high compared to its median. Part of that is the
#    9,999 rows, and part is expensive items sold in bulk.

# Drop the 9,999 placeholder rows. They aren't real orders, and they would
# make total revenue and average quantity look much bigger than they are.
print("Rows with quantity 9999:", (df["quantity_sold"] == 9999).sum())
df = df[df["quantity_sold"] != 9999]
print("Shape after dropping 9999 rows:", df.shape)
print(df.describe())

# Exercise 7
print("\n=== Exercise 7: Save ===")
df.to_csv("data/clean_sales.csv", index=False)

# Reload plain: order_date comes back as text because a CSV has no date type.
check = pd.read_csv("data/clean_sales.csv")
check.info()

# Reload with parse_dates so order_date is datetime64 again. Use this in Lab 15.
check = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
check.info()
print("Final shape:", check.shape)