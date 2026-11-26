import pandas as pd
import numpy as np
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)


print("\nЗадание 7")
df = pd.read_csv('orders.csv')
df1 = df.copy()

df1['client_clean'] = df1['client'].str.strip().str.title()
df1['city_clean'] = df1['city'].str.strip().str.title()
df1['category_clean'] = df1['category'].str.strip().str.lower()
df1['product_clean'] = df1['product'].str.strip().str.upper()
df1['revenue'] = (df1['qty'] * df1['price'] * (1-df1['discount'])).round(2)

print(df1[['client_clean', 'city_clean', 'category_clean', 'product_clean', 'revenue']].head())

print("\nЗадание 8")
df2 = df1.copy()

df2['revenue_rank'] = df2['revenue'].rank(ascending=False, method='dense').astype(int)
df2 = df2.sort_values(by=['revenue', 'order_date'], ascending=[False, True])

print(df2)

print("\nЗадание 9")
df3 = df2.copy()

df3['order_date'] = pd.to_datetime(df3['order_date'])
df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter
df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.weekday >= 5
df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df3['delivery_days'], unit='D')
df3['days_to_month_end'] = df3['order_date'].dt.days_in_month - df3['order_date'].dt.day

cols = [
    'order_id',
    'order_date',
    'order_year',
    'order_month',
    'order_quarter',
    'order_weekday',
    'is_weekend',
    'delivery_date',
    'days_to_month_end',
]
print(df3[cols].head())

print("\nЗадание 10")
dcols = ['client_clean', 'order_date', 'product_clean']
counts = df3.groupby(dcols)['order_id'].transform('count')

df4 = df3.copy()
df4['duplicate_group_flag'] = counts > 1

df4 = (
    df4.sort_values(by='revenue', ascending=False)
    .drop_duplicates(subset=dcols, keep='first')
    .sort_values(by='order_id', ascending=True)
)

print(df4[df4['duplicate_group_flag']][cols].to_string(index=False))

print("\nЗадание 11")
df5 = df4.copy()
bins = [0, 1000, 5000, 20000, np.inf]
labels = ['low', 'medium', 'high', 'vip']
df5['revenue_segment'] = pd.cut(
    df5['revenue'], bins=bins, labels=labels, right=False
)

status_map = {
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат',
}
df5['status_ru'] = df5['status'].str.strip().str.lower().map(status_map)
df5['promo_used'] = df5['promo_code'].str.strip() != 'NO_PROMO'

cols1 = [
    'order_id',
    'revenue',
    'revenue_segment',
    'status',
    'status_ru',
    'promo_code',
    'promo_used',
]
print(df5[cols1].to_string(index=False))

print("\nЗадание 12")
df6 = df5.copy()

conditions = [
    df6['status'].str.strip().str.lower().isin(['cancelled', 'returned']),
    (df6['revenue'] >= 20000) & (df6['delivery_days'] <= 3),
    df6['revenue'] >= 5000,
]
choices = ['archive', 'A', 'B']
df6['priority'] = np.select(conditions, choices, default='C')


df6['manager_email'] = (df6['manager'].str.strip().str.lower().str.replace(r'\s+', '.', regex=True) + '@shop.ru')

df6['final_comment'] = (
    df6['client_clean'].astype(str)
    + ': '
    + df6['priority'].astype(str)
    + ', '
    + df6['revenue_segment'].astype(str)
)

df6.to_csv('orders_final.csv', index=False)

cols2 = [
    'order_id',
    'priority',
    'manager_email',
    'final_comment',
]
print(df6[cols2].to_string(index=False))