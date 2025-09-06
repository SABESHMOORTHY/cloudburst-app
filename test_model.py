import pickle
import numpy as np

# Load the model
model = pickle.load(open("cbmodel.pkl","rb"))

# Test cases
test_cases = [
    # Normal weather case
    {
        "name": "Normal Weather (Clear Spring Day)",
        "data": [9.47222, 7.38889, 0.89, 14.1197, 251, 15.8263, 1015.13],
        "expected": "NORMAL WEATHER"
    },
    # High risk cloudburst case
    {
        "name": "High Risk Storm",
        "data": [15.5, 13.25, 0.95, 25.5, 270, 5.0, 1005],
        "expected": "SEVERE CLOUDBURST"
    },
    # Another normal weather case
    {
        "name": "Pleasant Summer Evening",
        "data": [18.75, 17.8, 0.65, 6.2, 180, 20.0, 1020.25],
        "expected": "NORMAL WEATHER"
    }
]

print("Testing CloudBurst Model Predictions:")
print("=" * 50)

for test in test_cases:
    pred = [test["data"]]
    result = model.predict(pred)
    probability = model.predict_proba(pred)
    
    prob_0 = probability[0][0] * 100
    prob_1 = probability[0][1] * 100
    
    print(f"\nTest: {test['name']}")
    print(f"Expected: {test['expected']}")
    print(f"Model Result: {result[0]}")
    print(f"Prob_0 (Class 0): {prob_0:.2f}%")
    print(f"Prob_1 (Class 1): {prob_1:.2f}%")
    print("-" * 30)
