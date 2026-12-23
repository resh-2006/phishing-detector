import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

data = {
    'url_length': [20, 120, 25, 150, 30, 110, 22, 140],
    'has_ip': [0, 1, 0, 1, 0, 1, 0, 1],
    'has_at': [0, 1, 0, 1, 0, 1, 0, 1],
    'num_dots': [2, 6, 2, 7, 3, 5, 2, 6],
    'has_https': [1, 0, 1, 0, 1, 0, 1, 0],
    'label': [0, 1, 0, 1, 0, 1, 0, 1]
}
df = pd.DataFrame(data)
X = df.drop('label', axis=1)
y = df['label']

model = RandomForestClassifier()
model.fit(X, y)
joblib.dump(model, 'model.pkl')
print("Model Trained & Saved as model.pkl")