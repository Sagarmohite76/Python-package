import pandas as pd
import numpy as np
import sagaranalysis as sa

def main():
    print("--- 1. Generating Mock Dirty Dataset ---")
    np.random.seed(42)
    n_rows = 200
    
    # Construct mock data
    data = {
        "User ID": range(1000, 1000 + n_rows),
        "Full Name": [f"User_{i}" for i in range(n_rows)],
        "Annual Income ($)": [f"${np.random.randint(40000, 120000):,}" if np.random.rand() > 0.15 else None for _ in range(n_rows)], # numbers as strings with currency and commas, some missing
        "Registration Date": [pd.Timestamp("2026-01-01") + pd.Timedelta(days=np.random.randint(0, 180)) for _ in range(n_rows)], # datetimes
        "Is Active Customer": np.random.choice(["Yes", "No", None], size=n_rows, p=[0.7, 0.25, 0.05]), # booleans as strings with nulls
        "ConstantColumn": [9.81] * n_rows, # constant
        "HighlyMissing": [np.random.choice(["A", None], p=[0.1, 0.9]) for _ in range(n_rows)], # > 60% missing
        "Age": [np.random.randint(18, 75) if np.random.rand() > 0.05 else None for _ in range(n_rows)], # numeric with some missing
        "Spent Amount": np.random.exponential(scale=200, size=n_rows) # highly skewed
    }
    
    # Introduce some outliers in Age
    data["Age"][10] = 150
    data["Age"][50] = -5
    
    df = pd.DataFrame(data)
    
    # Introduce duplicates
    df = pd.concat([df, df.iloc[:10]], ignore_index=True)
    
    # Convert registration date to string to test datetime coercion
    df["Registration Date"] = df["Registration Date"].dt.strftime("%Y-%m-%d")
    df.loc[15, "Registration Date"] = "invalid-date-format"
    
    print(f"Original shape: {df.shape}")
    print("\nOriginal columns:")
    print(df.columns.tolist())
    
    print("\n--- 2. Cleaning Data in One Line ---")
    cleaned_df = sa.clean(df)
    
    print("\nCleaned columns:")
    print(cleaned_df.columns.tolist())
    print(f"Cleaned shape: {cleaned_df.shape}")
    
    # Print the cleaning summary from metadata
    summary = cleaned_df.attrs["cleaning_summary"]
    print("\n--- Cleaning Report Summary ---")
    print(summary.report())
    
    print("\n--- 3. Running EDA Profile ---")
    # Specify target as 'is_active_customer'
    report = sa.analysis(cleaned_df, target="is_active_customer")
    
    # Display statistics summary dataframe
    print("\nDataFrame Profile Summary:")
    print(report.summary().to_string(index=False))
    
    # Display generated insights
    print("\nGenerated Key Insights:")
    insights = report.insights()
    for cat, items in insights.items():
        print(f"[{cat.upper()}]")
        for item in items:
            print(f"  - {item}")
            
    print("\n--- 4. Automatically Opening HTML Report in Browser ---")
    report.show()

if __name__ == "__main__":
    main()
