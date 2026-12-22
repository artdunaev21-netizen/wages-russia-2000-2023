from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Зарплаты в России', layout='wide')
data = pd.read_csv(Path(__file__).with_name('data.csv'), index_col='Год')
st.caption('РОССИЯ  /  РЫНОК ТРУДА  /  2000–2023')
st.title('Как менялась покупательная способность зарплат?')
st.write('Средняя начисленная зарплата в организациях до налогов. Выберите период и способ сравнения.')
lo, hi = st.sidebar.slider('Период', 2000, 2023, (2000, 2023))
adjust = st.sidebar.checkbox('В ценах 2023 года', value=True)
sectors = st.sidebar.multiselect('Отрасли', list(data.columns[:2]), default=list(data.columns[:2]))
if not sectors or hi <= lo:
    st.info('Выберите отрасль и хотя бы два года.')
    st.stop()
prices = (1 + data['Инфляция']/100).cumprod()
pay = data[sectors]
real = pay.mul(prices.iloc[-1]/prices, axis=0)
series = (real if adjust else pay).loc[lo:hi]
for box, col in zip(st.columns(len(sectors)), sectors):
    x = series[col]
    box.metric(f'{col} · {hi}', f'{x.iloc[-1]:,.0f} ₽'.replace(',', ' '), f'{(x.iloc[-1]/x.iloc[0]-1)*100:+.1f}% с {lo} г.')
st.subheader('В месяц, руб. ' + ('в ценах 2023 года' if adjust else 'в текущих ценах'))
st.line_chart(series)
st.subheader('Прирост к предыдущему году, %')
st.bar_chart(series.pct_change().dropna()*100, stack=False)
st.caption('Инфляция за декабрь к декабрю приближённо отражает изменение среднегодовых цен. С 2017 года изменился классификатор отраслей.')
with st.expander('Реальный прирост и изменение безработицы'):
    changes = real.loc[lo:hi].pct_change().dropna()*100
    delta = data['Безработица'].loc[lo:hi].diff().dropna()
    if len(delta) >= 3:
        for col in sectors:
            st.write(f'{col} · корреляция Пирсона {changes[col].corr(delta):.2f}')
        st.caption('Сравниваем прирост зарплат в процентах с изменением безработицы в процентных пунктах. Корреляция не доказывает причинную связь.')
    else:
        st.write('Для расчёта выберите хотя бы четыре года.')
st.dataframe(series.round(2))
st.download_button('Скачать выбранные данные',series.round(2).to_csv().encode('utf-8-sig'),'wages.csv','text/csv')
st.markdown('[Росстат, оплата труда](https://rosstat.gov.ru/labor_market_employment_salaries) · [Сводка за 2021–2023 гг., с. 6](https://economics.ihbt.ifmo.ru/file/article/22831.pdf#page=6) · [Инфляция и безработица](https://www.russiaeconomy.org/ru/tools/indicators/)')
