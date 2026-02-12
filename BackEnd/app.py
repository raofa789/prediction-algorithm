# app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import arabic_reshaper
from bidi.algorithm import get_display

# دعم العربية
def ar(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

app = FastAPI()

# السماح لفرونت React بالاتصال
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # رابط React Dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تحميل البيانات
file_path = 'data.xlsx'
df = pd.read_excel(file_path)

df.dropna(inplace=True)
df = df[(df['الكمية السابقة'] > 0) & (df['الكمية الحالية'] > 0) &
        (df['السعر السابق'] > 0) & (df['السعر الحالي'] > 0)]

# حساب نسب التغير
df['نسبة تغير الكمية'] = (df['الكمية الحالية'] - df['الكمية السابقة']) / df['الكمية السابقة'] * 100
df['نسبة تغير السعر'] = (df['السعر الحالي'] - df['السعر السابق']) / df['السعر السابق'] * 100

X = df[['نسبة تغير الكمية', 'نسبة تغير السعر']]
y = df['السعر الحالي']

# تقسيم البيانات وتدريب النموذج
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(X_train, y_train)

# دالة اتخاذ القرار
def decision(current_price, predicted_price):
    return ar("شراء") if predicted_price > current_price else ar("بيع")

# API endpoint للتنبؤ بناءً على نسب التغير المدخلة
@app.get("/predict")
def predict(q_change: float, p_change: float):
    X_new = np.array([[q_change, p_change]])
    y_pred = model.predict(X_new)[0]
    
    # مثال: السعر الحالي نقدر نحسبه من آخر صف في Excel أو أي مصدر آخر
    current_price = df['السعر الحالي'].iloc[-1]
    
    dec = decision(current_price, y_pred)
    profit_loss = (y_pred - current_price) if dec == ar("شراء") else (current_price - y_pred)
    
    return {
        "current_price": float(current_price),
        "predicted_price": float(y_pred),
        "decision": dec,
        "profit_loss": float(profit_loss)
    }

# API endpoint لإرجاع كل بيانات الاختبار الخلفي
@app.get("/all-data")
def all_data():
    y_pred = model.predict(X_test)
    df_test = X_test.copy()
    df_test['السعر الحالي'] = y_test.values
    df_test['السعر المتوقع'] = y_pred
    df_test['القرار'] = [decision(c, p) for c, p in zip(df_test['السعر الحالي'], df_test['السعر المتوقع'])]
    df_test['الربح / الخسارة'] = np.where(
        df_test['القرار'] == ar("شراء"),
        df_test['السعر المتوقع'] - df_test['السعر الحالي'],
        df_test['السعر الحالي'] - df_test['السعر المتوقع']
    )
    return df_test.to_dict(orient='records')
