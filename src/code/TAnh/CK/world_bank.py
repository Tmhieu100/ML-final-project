import pandas as pd
import requests

URL = "https://api.worldbank.org/v2/country?format=json&per_page=400"
resp = requests.get(URL, timeout=30)
resp.raise_for_status()
_, rows = resp.json()

code_to_tier = {
    "HIC": "HighIncome",
    "UMC": "UpperMiddle",
    "LMC": "LowerMiddle",
    "LIC": "LowIncome",
}

wb_to_so = {
    "Viet Nam": "Vietnam",
    "Korea, Rep.": "South Korea",
    "Czechia": "Czech Republic",
    "Türkiye": "Turkey",
    "Russian Federation": "Russia",
    "Egypt, Arab Rep.": "Egypt",
    "Venezuela, RB": "Venezuela",
    "Slovak Republic": "Slovakia",
    "Hong Kong SAR, China": "Hong Kong",
    "Taiwan, China": "Taiwan",
    "Lao PDR": "Laos",
    "Congo, Dem. Rep.": "DR Congo",
    "Congo, Rep.": "Congo",
    "Kyrgyz Republic": "Kyrgyzstan",
    "Cabo Verde": "Cape Verde",
    "Eswatini": "Swaziland",
}

records = []
for item in rows:
    inc_id = item.get("incomeLevel", {}).get("id")
    if inc_id in code_to_tier:
        name = item["name"].strip()
        records.append(
            {
                "Country": wb_to_so.get(name, name),
                "IncomeTier": code_to_tier[inc_id],
            }
        )

out = pd.DataFrame(records).drop_duplicates(subset=["Country"])
out_path = "./src/datasets/world_bank_income_fy27.csv"
out.to_csv(out_path, index=False, encoding="utf-8")
print(f"Đã lưu {len(out)} quốc gia (FY27) vào {out_path}")
print(out["IncomeTier"].value_counts())
