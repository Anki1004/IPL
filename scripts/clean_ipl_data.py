"""
IPL Data Cleaning Script
Author: Ankit Gupta
Project: IPL Analytics Dashboard (2008-2026)

Fixes the two main data quality issues in the raw IPL ball-by-ball dataset:
1. Team name inconsistencies (rebrands across seasons)
2. Venue name inconsistencies (same stadium, multiple spellings)
"""

import pandas as pd

INPUT_PATH = "IPL.csv"
OUTPUT_PATH = "IPL_cleaned.csv"

# ----------------------------------------------------------------------
# 1. Team name standardization
# Maps each historical name → its current/canonical name
# ----------------------------------------------------------------------
TEAM_RENAME_MAP = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiant": "Rising Pune Supergiants",
}

# ----------------------------------------------------------------------
# 2. Venue name standardization
# Many venues appear with/without city suffix, or were renamed.
# ----------------------------------------------------------------------
VENUE_RENAME_MAP = {
    # Bengaluru
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium",
    "M.Chinnaswamy Stadium": "M Chinnaswamy Stadium",
    # Delhi (Feroz Shah Kotla renamed to Arun Jaitley in 2019)
    "Arun Jaitley Stadium, Delhi": "Arun Jaitley Stadium",
    "Feroz Shah Kotla": "Arun Jaitley Stadium",
    # Mumbai
    "Brabourne Stadium, Mumbai": "Brabourne Stadium",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium",
    "Dr DY Patil Sports Academy, Mumbai": "Dr DY Patil Sports Academy",
    # Kolkata
    "Eden Gardens, Kolkata": "Eden Gardens",
    # Chennai
    "MA Chidambaram Stadium, Chepauk": "MA Chidambaram Stadium",
    "MA Chidambaram Stadium, Chepauk, Chennai": "MA Chidambaram Stadium",
    # Hyderabad
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium",
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": "Rajiv Gandhi International Stadium",
    # Mohali
    "Punjab Cricket Association IS Bindra Stadium, Mohali": "Punjab Cricket Association IS Bindra Stadium",
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": "Punjab Cricket Association IS Bindra Stadium",
    "Punjab Cricket Association Stadium, Mohali": "Punjab Cricket Association IS Bindra Stadium",
    # Dharamsala
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": "Himachal Pradesh Cricket Association Stadium",
    # Pune
    "Maharashtra Cricket Association Stadium, Pune": "Maharashtra Cricket Association Stadium",
    "Subrata Roy Sahara Stadium": "Maharashtra Cricket Association Stadium",
    # Jaipur
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium",
    # Visakhapatnam
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam":
        "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium",
    # Ahmedabad (renamed)
    "Sardar Patel Stadium, Motera": "Narendra Modi Stadium, Ahmedabad",
    # New Chandigarh / Mullanpur
    "Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh":
        "Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur",
}


def clean_ipl_data(input_path: str, output_path: str) -> pd.DataFrame:
    print(f"📂 Loading {input_path}...")
    df = pd.read_csv(input_path, low_memory=False)
    print(f"   {len(df):,} rows × {len(df.columns)} columns")

    # 1. Drop redundant index column
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # 2. Date column → datetime
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # 3. Standardize team names across all team columns
    team_cols = ["batting_team", "bowling_team", "toss_winner",
                 "match_won_by", "superover_winner"]
    for col in team_cols:
        if col in df.columns:
            df[col] = df[col].replace(TEAM_RENAME_MAP)

    # 4. Standardize venue names
    df["venue"] = df["venue"].replace(VENUE_RENAME_MAP)

    # 5. Standardize city names
    df["city"] = df["city"].replace({"Bangalore": "Bengaluru"})

    # 6. Save
    df.to_csv(output_path, index=False)

    print(f"\n✅ Cleaning complete:")
    print(f"   Unique teams: {df['batting_team'].nunique()} (was 19)")
    print(f"   Unique venues: {df['venue'].nunique()} (was 59)")
    print(f"\n💾 Saved → {output_path}")

    return df


if __name__ == "__main__":
    clean_ipl_data(INPUT_PATH, OUTPUT_PATH)
