import pandas as pd
import pickle
from sklearn.linear_model import LinearRegression

# Load dataset
df = pd.read_csv("median_replaced.csv")

# Select features
X = df[['Year', 'Coal', 'Oil', 'Gas', 'Cement', 'Flaring', 'Other', 'Per Capita']]

# Target
y = df['Total']

# Train model
model = LinearRegression()
model.fit(X, y)

# Save model
with open("carbon_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ New model created successfully!")