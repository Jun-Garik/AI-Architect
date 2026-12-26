import pandas as pd
import streamlit as st

from analysis import compare_models, number, percent, show_days, show_history, show_one
from model import ROOT, rank, read_queue


st.set_page_config(page_title='Приоритет уведомлений', page_icon='✉️')


def show_queue():
    st.title('Приоритет уведомлений')
    st.write('Если отправить можно только часть уведомлений, какие выбрать? '
             'Сравниваю отбор по числу сессий с прогнозом открытия.')
    mode = st.radio('Данные', ['Учебный пример', 'Загрузить CSV'], horizontal=True,
                    label_visibility='collapsed')
    demo = mode == 'Учебный пример'
    source = 'demo'
    if demo:
        data = pd.read_csv(ROOT / 'data/demo.csv.gz')
        st.caption('12 ноября - 13 декабря 2025 года · Известно, какие уведомления открыли.')
    else:
        st.download_button('Скачать пример CSV', (ROOT / 'example.csv').read_bytes(), 'example.csv', 'text/csv')
        upload = st.file_uploader('Список уведомлений с историей открытий', type='csv')
        if upload is None:
            st.stop()
        source = upload.file_id
        try:
            data = read_queue(upload)
        except (ValueError, UnicodeError) as error:
            st.error(f'Не удалось прочитать CSV. {error}')
            st.stop()

    share = st.slider('Какую долю уведомлений выбрать, %', 1, 100, 20)
    limit = max(1, len(data) * share // 100)
    st.caption(f'В очереди {number(limit)} из {number(len(data))}. При равной оценке берём первую строку из списка.')
    try:
        ranked = rank(data)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    top = ranked.head(limit)
    if demo:
        baseline = int(ranked.loc[ranked.session_rank <= limit, 'opened'].sum())
        hits = int(top.opened.sum())
        a, b, c = st.columns(3)
        a.metric('По сессиям', percent(baseline / limit))
        b.metric('По модели', percent(hits / limit))
        c.metric('Разница, п. п.', f'{100 * (hits - baseline) / limit:+.2f}'.replace('.', ','))
        st.write(f'В выборке модели **{number(hits)}** открытий, в выборке по сессиям - **{number(baseline)}**. '
                 f'Среди всех отправок открыли {percent(data.opened.mean())}.')
        st.caption('Все уведомления уже отправлены. Сравниваем два способа отбора по фактическим открытиям.')
        checked = ranked.sort_index()
        with st.expander('Что показал анализ'):
            show_history(checked)
        with st.expander('Почему выбрал эту модель'):
            compare_models(checked, limit)
            st.markdown('**Проверка по дням**')
            show_days(checked, share)

    names = {'price_drop': 'Снижение цены', 'promotion': 'Акция', 'system': 'Системное',
             'recommendation': 'Рекомендация', 'cart_reminder': 'Корзина'}
    if not demo:
        st.write(f'Средняя вероятность открытия в очереди - **{percent(top.probability.mean())}**.')
        st.caption('На графике средний прогноз по типу уведомления среди выбранных строк. '
                   'Фактические открытия в загруженном списке неизвестны.')
        groups = top.groupby(top.notification_type.map(names)).probability.mean() * 100
        st.bar_chart(groups.rename('Прогноз, %'), y_label='Прогноз, %', height=205, color='#096859')

    with st.expander('Разобрать уведомление'):
        show_one(ranked, limit, demo, names, source)

    st.subheader('Очередь по модели')
    st.download_button('Скачать очередь в CSV', top.to_csv(index=False).encode('utf-8-sig'),
                       'priority.csv', 'text/csv')
    table = pd.DataFrame({
        '№': top.row_id, 'Тип': top.notification_type.map(names),
        'Прогноз': top.probability.map(percent), 'Сессий за 30 дн.': top.sessions_30d,
        'Открытий за 30 дн.': top.opens_30d.astype(int),
        'По сессиям в лимите': (top.session_rank <= limit).map({True: 'Да', False: 'Нет'})
    })
    if demo:
        table['Открыто'] = top.opened.map({1: 'Да', 0: 'Нет'})
    st.dataframe(table, hide_index=True, width='stretch', height=350)


page = st.navigation([
    st.Page(show_queue, title='Очередь', default=True),
    st.Page('results.py', title='Результаты моделей', url_path='results')
], position='top')
page.run()
