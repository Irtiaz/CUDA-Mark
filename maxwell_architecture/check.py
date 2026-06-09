import pandas as pd
from predict_vpt import predict_vpt

df = pd.read_csv("data.csv").map(lambda x: int(x, 16))
df['predicted_vpt'] = df.apply(lambda row: predict_vpt(row['bid'], row['tid'], row['vla']), axis=1)
matches = (df['predicted_vpt'] == df['vpt']).sum()
total_rows = len(df)
print(f"Matches: {matches} / {total_rows}")

if matches == total_rows:
    print("Success! Prediction formula perfectly matches the actual data.")
else:
    print("Discrepancy found. Some predictions do not match the actual VPT.")
    mismatches = df[df['predicted_vpt'] != df['vpt']]
    print(mismatches[['bid', 'tid', 'vla', 'vpt', 'predicted_vpt']].head())
    exit(1)

