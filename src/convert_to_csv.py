import pandas as pd
import pickle

# Load the pickle file
with open("landmarks.pkl", "rb") as f:
    data = pickle.load(f)

# Convert to DataFrame
df = pd.DataFrame(data)

# Save as CSV
df.to_csv("landmarks.csv", index=False)
print("landmarks.csv created!")
