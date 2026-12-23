import pandas as pd

# wb = pd.read_csv("./src/datasets/world_bank_income_fy27.csv")
# vals = wb["Country"].values.tolist()
# print(vals)

ori = pd.read_csv("./src/datasets/results.csv")
# vals = ori["Country"].values.unique().tolist()
# print(vals)

vals = ori["LanguageHaveWorkedWith"].values.unique().tolist()
print(vals)
