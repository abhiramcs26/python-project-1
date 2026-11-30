import numpy as np
import pandas as pd


def comparator(df: pd.DataFrame) -> dict[str, bool]:
    months = [
     "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
     "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"
    ]

    raw_arr = df[months].to_numpy(dtype=float)
    computed_annual = np.sum(raw_arr, axis=1)
    computed_sw = np.sum(raw_arr[:, 5:9], axis=1) #JUN, JUL, AUG, SEP are sw monsoon

    csv_annual = df["ANNUAL"].to_numpy(dtype=float)
    csv_sw = df["SW_Monsoon"].to_numpy(dtype=float)

    print("- Annual & SW Monsoon Comparison -")
    print(f"Annual Total     -> Calculated: {np.sum(computed_annual):.2f} mm | CSV: {np.sum(csv_annual):.2f} mm")
    print(f"SW Monsoon Total -> Calculated: {np.sum(computed_sw):.2f} mm | CSV: {np.sum(csv_sw):.2f} mm")

    annual_confirm = bool(np.allclose(computed_annual, csv_annual))
    sw_match = bool(np.allclose(computed_sw, csv_sw))

    return {
     "annual_match": annual_confirm,
     "sw_monsoon_match": sw_match,
    }


if __name__ == "__main__":
    df = pd.read_csv("data/processed/clean_kerala_monsoon.csv")
    results = comparator(df)
    print(f"Annual totals match CSV    : {results['annual_match']}")
    print(f"SW Monsoon totals match CSV: {results['sw_monsoon_match']}")


''' '''
#Question 5 - FInding extreme drought and rainfall years by computing the z-score of the rainfall data

def standardize_annual(annual_arr):
    mean = np.mean(annual_arr)
    std = np.std(annual_arr)
    return (annual_arr - mean) / std


def get_drought_years(years, z_scores):
    drought_m = z_scores < -1.5
    return set(int(y) for y in years[drought_m])


def get_extreme_years(years,z_scores):
    extreme_m = (z_scores > 1.5) | (z_scores < -1.5)
    return set(int(y) for y in years[extreme_m])


def find_peak_anomaly_decade(extreme_years):
    decades = {}
    for year in extreme_years:
        decade = (year // 10) * 10
        decades[decade] = decades.get(decade, 0) + 1

    peak_decade = max(decades, key=decades.get)
    return peak_decade, decades[peak_decade]

if __name__ == "__main__":
    df = pd.read_csv("data/processed/clean_kerala_monsoon.csv")


    years = df["YEAR"].to_numpy(dtype=int)
    annual_arr = df["ANNUAL"].to_numpy(dtype=float)
    june_arr = df["JUN"].to_numpy(dtype=float)

    z_scores = standardize_annual(annual_arr)

    flood_pairs = filter(lambda x: x[1] > 1.5, zip(years, z_scores))
    flood_years = set(int(x[0]) for x in flood_pairs)

    drought_years = get_drought_years(years, z_scores)
    extreme_years = get_extreme_years(years, z_scores)
    peak_decade, peak_count = find_peak_anomaly_decade(extreme_years)

    print("\n- Q5: Extreme Anomaly Masking -")
    print(f"Extreme Flood Years (Z > +1.5) : {sorted(flood_years)}")
    print(f"Severe Drought Years (Z < -1.5): {sorted(drought_years)}")
    print(f"Peak Anomaly Decade            : {peak_decade}s ({peak_count} extreme years)")

''' '''

#Quetsion 6 - Here we are trying to solve design_matrix * [b0,b1] = june_arr , solving for b0,b1


def build_design_matrix(years):
    col1 = np.ones(len(years), dtype=float)
    return np.column_stack((col1, years.astype(float)))


def fit_june_ols(design_matrix, june_arr):
    coeffs, _, _, _ = np.linalg.lstsq(design_matrix, june_arr, rcond=None)
    b0 = float(coeffs[0])
    b1 = float(coeffs[1])
    return b0, b1

if __name__ == "__main__":
    df = pd.read_csv("data/processed/clean_kerala_monsoon.csv")

    years = df["YEAR"].to_numpy(dtype=int)
    annual_arr = df["ANNUAL"].to_numpy(dtype=float)
    june_arr = df["JUN"].to_numpy(dtype=float)

    design_matrix = build_design_matrix(years)
    b0, b1 = fit_june_ols(design_matrix, june_arr)
    decadal_slope = list(map(lambda slope: slope * 10, [b1]))[0]

    print("\n- Q6: June Onset Rainfall Trend -")
    print(f"Intercept (b0) : {b0:.4f} mm")
    print(f"Annual Slope   : {b1:.4f} mm/year")
    print(f"Decadal Slope  : {decadal_slope:.4f} mm/decade")

def rolling_analysis(df):
    df = df.sort_values("YEAR")
    rolling_mean = df["SW_Monsoon"].rolling(10).mean()
    rolling_std = df["SW_Monsoon"].rolling(10).std()
    print(rolling_mean.isna().sum())
    print(rolling_std.isna().sum())
    rolling_mean = rolling_mean.bfill()
    rolling_std = rolling_std.bfill()
    print("Rolling Mean:")
    print(rolling_mean)
    print("Rolling Standard Deviation:")
    print(rolling_std)
    return rolling_mean, rolling_std
bins = [1900, 1930, 1960, 1990, 2017]
labels = [
    "1901-1930",
    "1931-1960",
    "1961-1990",
    "1991-2017"
]
def calculate_cv(x):
    return (x.std() / x.mean()) * 100
def epoch_analysis(df):
    df = df.sort_values("YEAR")
    df["Epoch"] = pd.cut(df["YEAR"], bins=bins, labels=labels)
    grouped = df.groupby("Epoch")[["SW_Monsoon", "NE_Monsoon"]]
    mean = grouped.mean()
    std = grouped.std()
    cv = (std / mean) * 100
    print("Mean:")
    print(mean)
    print("Standard Deviation:")
    print(std)
    print("Coefficient of Variation (%):")
    print(cv)
    summary = grouped.agg(["mean", "std", calculate_cv])
    print("Epoch Summary:")
    print(summary)
    print("Seasonal Pivot Table:")
    pivot = pd.pivot_table(
        df,
        index="Epoch",
        values=["SW_Monsoon", "NE_Monsoon"],
        aggfunc=["mean", "std", calculate_cv],
        margins=True,
        observed=True
    )
    print(pivot.round(2))
    return pivot
def monthly_analysis(df):
    months = [
        "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
        "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"
    ]
    long_df = pd.melt(
        df,
        id_vars=["YEAR"],
        value_vars=months,
        var_name="Month",
        value_name="Rainfall_mm"
    )
    top5 = long_df.sort_values("Rainfall_mm", ascending=False).head(5)
    print("Monthly Rainfall Data:")
    print(long_df)
    print("Top 5 Wettest Months:")
    print(top5)
    print("Reshaped Dataset Shape:", long_df.shape)
    return long_df, top5

if __name__ == "__main__":
    df = pd.read_csv("data/processed/clean_kerala_monsoon.csv")

    print("\n--- Q7: Rolling Analysis ---")
    rolling_analysis(df)

    print("\n--- Q8: Epoch Analysis ---")
    epoch_analysis(df)

    print("\n--- Q9: Monthly Analysis ---")
    monthly_analysis(df)