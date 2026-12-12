import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title='Superstore Sales Analysis', layout='wide')
st.title('Superstore Sales Analysis')

@st.cache_data
def load_data():
    data = pd.read_csv(Path(__file__).parent / 'Superstore_Sales_utf8.csv')
    data['Order_Date'] = pd.to_datetime(data['Order_Date'], format='%m/%d/%Y')
    return data

df = load_data()

with st.expander('Input Data and Examples'):
    st.dataframe(df)
    st.bar_chart(df, x='Category', y='Sales')
    category_totals = df.groupby('Category', as_index=False)[['Sales', 'Profit', 'Quantity']].sum()
    st.dataframe(category_totals)
    st.bar_chart(category_totals, x='Category', y='Sales', color='#0044ff')
    sales_by_month = df.set_index('Order_Date')['Sales'].resample('ME').sum()
    st.dataframe(sales_by_month)
    st.line_chart(sales_by_month)

st.header('Explore Sales by Category')
category = st.selectbox('Category', sorted(df['Category'].unique()))
category_data = df[df['Category'] == category]
options = sorted(category_data['Sub_Category'].unique())
selected = st.multiselect('Subcategories', options, default=options, key=f'subcategories_{category}')
filtered = category_data[category_data['Sub_Category'].isin(selected)]

if filtered.empty:
    st.info('Select at least one subcategory to view sales and profit.')
else:
    st.subheader('Monthly Sales')
    monthly_sales = filtered.set_index('Order_Date')['Sales'].resample('ME').sum()
    st.line_chart(monthly_sales, y_label='Sales ($)', x_label='Month')

    total_sales = filtered['Sales'].sum()
    total_profit = filtered['Profit'].sum()
    margin = 100 * total_profit / total_sales if total_sales else None
    all_sales = df['Sales'].sum()
    overall_margin = 100 * df['Profit'].sum() / all_sales if all_sales else None
    col1, col2, col3 = st.columns(3)
    col1.metric('Total Sales', f'${total_sales:,.2f}')
    col2.metric('Total Profit', f'${total_profit:,.2f}')
    delta = f'{margin - overall_margin:+.2f} pp' if margin is not None and overall_margin is not None else None
    col3.metric('Overall Profit Margin', f'{margin:.2f}%' if margin is not None else 'N/A', delta=delta)
    if overall_margin is not None:
        st.caption(f'All-product profit margin: {overall_margin:.2f}%. Delta is measured in percentage points. Profit margin = total profit / total sales × 100.')
