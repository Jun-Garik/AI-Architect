import pandas as pd
import streamlit as st
from sklearn.metrics import average_precision_score, roc_auc_score

from analysis import method_scores, number, percent
from model import ROOT, rank

st.title('Результаты моделей')
st.write('Сравниваю пять способов отбора на одних и тех же уведомлениях с известными ответами.')
data = pd.read_csv(ROOT / 'data/demo.csv.gz')
rows = rank(data).sort_index()
share = st.slider('Какую долю уведомлений выбрать, %', 1, 100, 20)
limit = max(1, len(data) * share // 100)
st.caption(f'В каждом списке {number(limit)} из {number(len(data))} уведомлений.')

target = rows.set_index('row_id').opened
results = []
for name, score in method_scores(rows).items():
    selected = target.loc[score.nlargest(limit).index]
    auc = roc_auc_score(target, score)
    ap = average_precision_score(target, score)
    results.append([name, number(selected.sum()), percent(selected.mean()),
                    f'{auc:.3f}'.replace('.', ','), f'{ap:.3f}'.replace('.', ',')])

columns = ['Способ', 'Открыли', 'Доля', 'ROC-AUC', 'AP']
st.table(pd.DataFrame(results, columns=columns).set_index('Способ'))
st.caption('Доля показывает, сколько уведомлений открыли среди выбранных. '
           'ROC-AUC и AP считаю по всему списку, поэтому от лимита они не зависят.')

st.subheader('Проверка на четырёх периодах')
st.write('Здесь лимит фиксированный - 20%. Перед каждым периодом заново обучал '
         'регрессию с историей открытий. В каждом списке по 1 891 уведомлению.')
periods = pd.read_csv(ROOT / 'Эксперимент/periods.csv', parse_dates=['Начало', 'Конец'])
periods['Период'] = periods.Начало.dt.strftime('%d.%m') + ' - ' + periods.Конец.dt.strftime('%d.%m')
periods['Разница'] = periods['Регрессия с историей'] - periods['Сессии']
periods = periods.rename(columns={'Сессии': 'По сессиям', 'Регрессия с историей': 'По модели'})
st.table(periods.set_index('Период')[['По сессиям', 'По модели', 'Разница']])
st.caption('В таблице число открытых уведомлений. Границы периодов проходят внутри дня. '
           'Все даты за 2025 год.')
