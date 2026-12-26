import pandas as pd
import streamlit as st

from model import ROOT, rank


def number(value):
    return f'{value:,}'.replace(',', ' ')


def percent(value):
    return f'{100 * value:.2f} %'.replace('.', ',')


def show_history(data):
    st.write('Слева отправки сгруппированы по числу заходов в приложение. '
             'Справа оставил только тех, кто заходил четыре раза, и сравнил их прошлые открытия.')
    four = data[data.sessions_30d == 4]
    left, right = st.columns(2)
    for panel, rows, field, title in [
        (left, data, 'sessions_30d', 'Сессии за 30 дней'),
        (right, four, 'opens_30d', 'Прошлые открытия при 4 сессиях')
    ]:
        groups = rows.groupby(rows[field].clip(upper=4)).opened.mean().reindex(range(5))
        groups.index = ['0', '1', '2', '3', '4+']
        panel.write(f'**{title}**')
        panel.bar_chart((groups * 100).rename('Доля открытий, %'), height=195,
                        y_label='Открыли, %', color='#096859')
    no_opens = four.loc[four.opens_30d == 0, 'opened']
    frequent = four.loc[four.opens_30d >= 4, 'opened']
    st.write(f'Без открытий за прошлые 30 дней доля составила **{percent(no_opens.mean())}** '
             f'({no_opens.sum()} из {len(no_opens)}). При четырёх открытиях и более - '
             f'**{percent(frequent.mean())}** ({frequent.sum()} из {len(frequent)}).')
    st.caption('Одна строка - одна отправка. Число сессий и открытий считаю за 30 дней до неё. '
               'Высота столбца показывает, какую долю текущих уведомлений открыли.')


def method_scores(data):
    scores = pd.read_csv(ROOT / 'data/comparison.csv.gz').set_index('row_id')
    rows = data.set_index('row_id')
    if not scores.index.equals(rows.index):
        raise ValueError('Списки уведомлений различаются. Повторите обучение.')
    return {
        'По сессиям': rows.sessions_30d,
        'Регрессия без истории': scores.logistic_base,
        'Бустинг без истории': scores.boost_base,
        'Бустинг с историей': scores.boost_history,
        'Регрессия с историей': rows.probability
    }


def compare_models(data, limit):
    rows = data.set_index("row_id")
    results = []
    for name, score in method_scores(data).items():
        chosen = score.nlargest(limit).index
        count = int(rows.loc[chosen, 'opened'].sum())
        results.append([name, number(count), percent(count / limit)])
    st.write(f'Каждый способ выбирает {number(limit)} уведомлений из одного списка. '
             'Сначала я сравнил модели без прошлых открытий, затем добавил историю.')
    st.table(pd.DataFrame(results, columns=['Способ', 'Открыли', 'Доля открытий']).set_index('Способ'))
    st.caption('В обеих версиях есть число сессий, тип и час отправки, срок с регистрации '
               'и частота рассылки. История добавляет прошлые открытия, их давность и долю, '
               'а также количество отправок старше суток. Бустинг объединяет прогнозы нескольких деревьев.')
    st.write('Для приложения я выбрал логистическую регрессию с историей. '
             'При лимите 20% она отобрала больше всего открытых уведомлений на этом периоде.')


def daily_results(data, share):
    days = data.sent_at_msk.str[:10]
    grouped = data.groupby(days)
    result = grouped.size().to_frame('Отправлено')
    result['Лимит'] = (result['Отправлено'] * share // 100).clip(lower=1)
    for label, field in [('По сессиям', 'sessions_30d'), ('По модели', 'probability')]:
        # При равенстве сохраняем исходный порядок отправок внутри дня.
        place = grouped[field].rank(ascending=False, method='first')
        chosen = place <= days.map(result['Лимит'])
        result[label] = data.opened.where(chosen, 0).groupby(days).sum()
    result['Разница'] = result['По модели'] - result['По сессиям']
    result.index = pd.to_datetime(result.index).strftime('%d.%m')
    return result.rename_axis('Дата').reset_index()


def show_days(data, share):
    days = daily_results(data, share)
    wins = (days.Разница > 0).sum()
    ties = (days.Разница == 0).sum()
    losses = (days.Разница < 0).sum()
    limit = days['Лимит'].sum()
    st.write(f'Отбираю {share}% отдельно за каждый день. За весь период в каждом списке '
             f'**{number(limit)}** уведомлений. Округляю лимит вниз, минимум - одна строка в день.')
    st.write(f"Открытий по модели - **{number(days['По модели'].sum())}**, "
             f"по сессиям - **{number(days['По сессиям'].sum())}**. "
             f"Разница за период: **{int(days.Разница.sum()):+d}**.")
    st.caption(f'Всего дней: {len(days)}. Модель выиграла: {wins}. По сессиям лучше: {losses}. Ничья: {ties}.')
    st.dataframe(days, hide_index=True, height=222, width='stretch')
    st.caption('12 ноября и 13 декабря в данных есть только часть дня. Список за день известен '
               'задним числом. Признаки взяты на момент отправки.')


def show_one(ranked, limit, demo, names, source='demo'):
    first = '72972' if demo else str(ranked.iloc[0].row_id)
    value = st.text_input('Номер уведомления из столбца «№»', first,
                          key=f'row_{source}').strip()
    selected = ranked[ranked.row_id.astype(str) == value]
    if selected.empty:
        st.write('Такого номера в списке нет. Введите номер из таблицы и нажмите Enter.')
        return

    row = selected.iloc[0]
    st.write(f'**{names[row.notification_type]}** · {int(row.send_hour_msk):02d}:00-'
             f'{int(row.send_hour_msk):02d}:59 мск · Прогноз **{percent(row.probability)}**')
    st.write(f'За 30 дней: сессий - {int(row.sessions_30d)}, открытий - {int(row.opens_30d)}. '
             f'Отправок за неделю - {int(row.sent_7d)}.')
    if demo:
        mature = int(row.mature_sent)
        # Восстанавливаем число открытий из сглаженной доли (открыто + 1) / (отправлено + 2).
        opened = round(row.past_rate * (mature + 2) - 1)
        if mature:
            st.write(f'Среди прошлых отправок старше суток открыто **{opened} из {mature}**.')
        st.write('Это уведомление **открыли**.' if row.opened else 'Это уведомление **не открыли**.')

    def position(place):
        return f'место {number(place)}, ' + ('в лимите' if place <= limit else 'вне лимита')

    st.write(f'По сессиям - {position(row.session_rank)}. По модели - {position(row.model_rank)}.')
    st.caption('Попробуйте изменить только число сессий. Остальные признаки останутся прежними.')
    sessions = st.slider('Сессий за 30 дней', 0, max(25, int(row.sessions_30d)),
                         int(row.sessions_30d), key=f'sessions_{source}_{value}')
    trial = selected.assign(sessions_30d=sessions)
    score = rank(trial).probability.iloc[0]
    st.write(f'Прогноз в примере: **{percent(score)}**. Очередь рассчитана по исходным данным.')
