import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import arabic_reshaper
from bidi.algorithm import get_display

# دعم العربية (RTL)
def ar(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)

# اختيار خط يدعم العربية (Windows)
rcParams['font.family'] = 'Arial'

#  تحميل ملف Excel

file_path = 'data.xlsx'
df = pd.read_excel(file_path)

print(ar("تم تحميل البيانات:"))
print(df.head())

#  تنظيف البيانات

df.dropna(inplace=True)   # حذف أي صف يحتوي على قيمة مفقودة (NaN)
df = df[
    (df['الكمية السابقة'] > 0) &
    (df['الكمية الحالية'] > 0) &
    (df['السعر السابق'] > 0) &
    (df['السعر الحالي'] > 0)
]

print(ar("بعد تنظيف البيانات:"))
print(df.head())

#  حساب نسب التغير

df['نسبة تغير الكمية'] = (
    (df['الكمية الحالية'] - df['الكمية السابقة'])
    / df['الكمية السابقة'] * 100
)

df['نسبة تغير السعر'] = (
    (df['السعر الحالي'] - df['السعر السابق'])
    / df['السعر السابق'] * 100
)

print(ar("نسبة التغير:"))
print(df[['نسبة تغير الكمية', 'نسبة تغير السعر']].head())

#  تجهيز بيانات التدريب

# X ( المدخلات)
# y ( الهدف)

X = df[['نسبة تغير الكمية', 'نسبة تغير السعر']]
y = df['السعر الحالي']

# train_test_split => (Training80% / Testing 20%) يقسّم البيانات إلى جزئين

# ناتج التقسيم
#  X_train => 80% من المدخلات      
#  y_train => 80% من القيم الحقيقية
#  X_test => 20% من المدخلات
#  y_test => 20% من القيم الحقيقية

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
# إنشاء النموذج
model = LinearRegression()

# تدريب النموذج
model.fit(X_train, y_train)

print(ar("تم تدريب النموذج بنجاح"))

#  التنبؤ
y_pred = model.predict(X_test)
 #هذه الدالة تأخذ بيانات جديدة (في حالتنا X_test) التي لم يرها النموذج أثناء التدريب. ثم تحسب القيمة المتوقعة لكل صف بناءً على المعاملات التي تعلمها النموذج.

#  قرار شراء / بيع (RTL صحيح)

def decision(current_price, predicted_price):
    if predicted_price > current_price:
        return ar("شراء")
    else:
        return ar("بيع")

df_test = X_test.copy()
df_test['السعر الحالي'] = y_test.values
df_test['السعر المتوقع'] = y_pred
df_test['القرار'] = df_test.apply(
    lambda row: decision(row['السعر الحالي'], row['السعر المتوقع']),
    axis=1
)

#  Backtesting
df_test['الربح / الخسارة'] = np.where(
    df_test['القرار'] == ar("شراء"),
    df_test['السعر المتوقع'] - df_test['السعر الحالي'],
    df_test['السعر الحالي'] - df_test['السعر المتوقع']
)

# عرض النتائج

print(ar("نتائج الاختبار الخلفي (Backtest):"))
print(df_test[['السعر الحالي', 'السعر المتوقع', 'القرار', 'الربح / الخسارة']])

print(ar("متوسط الربح / الخسارة:"),
      df_test['الربح / الخسارة'].mean())

# الرسم البياني 
plt.figure(figsize=(10, 5))

plt.plot(
    df['نسبة تغير السعر'].values,
    label=ar("نسبة تغير السعر (%)"),
    marker='o'
)

plt.plot(
    df['نسبة تغير الكمية'].values,
    label=ar("نسبة تغير الكمية (%)"),
    marker='x'
)

plt.axhline(0, linestyle='--')  # خط الصفر للتوضيح

plt.title(ar("نِسَب التغيّر اليومية"))
plt.xlabel(ar("الأيام"))
plt.ylabel(ar("النسبة المئوية (%)"))
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


# حفظ النتائج في Excel
df_test.to_excel('backtest_results.xlsx', index=False)
print(ar("تم حفظ نتائج الاختبار الخلفي في ملف Excel"))
