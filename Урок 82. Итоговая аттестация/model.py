import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
NUMBERS = ['sessions_30d', 'sent_7d', 'tenure_days', 'send_hour_msk',
           'opens', 'opens_30d', 'days_since_open', 'mature_sent', 'past_rate']
FIELDS = ['row_id', 'notification_type', *NUMBERS]


def features(data):
    return pd.get_dummies(data[NUMBERS + ['notification_type']], dtype=float)


def read_queue(file):
    data = pd.read_csv(file, dtype={'row_id': str})
    missing = sorted(set(FIELDS) - set(data))
    if missing:
        raise ValueError('Не хватает полей: ' + ', '.join(missing))
    if data.empty or data[FIELDS].isna().any().any():
        raise ValueError('Нужны строки без пустых значений.')
    if data.row_id.duplicated().any() or not data.row_id.str.fullmatch('[0-9]+').all():
        raise ValueError('Укажите уникальные числовые row_id.')
    for field in NUMBERS:
        data[field] = pd.to_numeric(data[field], errors='coerce')
        if not np.isfinite(data[field]).all() or (data[field] < 0).any():
            raise ValueError(f'Проверьте поле {field}. Нужны неотрицательные числа.')
        if field not in ['days_since_open', 'past_rate'] and (data[field] % 1 != 0).any():
            raise ValueError(f'В поле {field} нужны целые числа.')
    if (data.sessions_30d > 2**53 - 1).any():
        raise ValueError('Слишком большое число сессий за месяц.')
    if (data.send_hour_msk > 23).any() or (data.past_rate > 1).any() or (data.opens_30d > data.opens).any():
        raise ValueError('Проверьте час, долю открытий и число открытий за месяц.')
    return data[FIELDS].copy()


def rank(data):
    params = json.loads((ROOT / 'model.json').read_text(encoding='utf-8'))
    types = [c.removeprefix('notification_type_') for c in params['columns']
             if c.startswith('notification_type_')]
    if not data.notification_type.isin(types).all():
        raise ValueError('Неизвестный тип уведомления. Сверьтесь с примером CSV.')
    x = features(data).reindex(columns=params['columns'], fill_value=0).to_numpy()
    # Те же средние и стандартные отклонения, что при обучении.
    z = (x - params['mean']) / params['scale']
    logit = z @ params['weights'] + params['intercept']
    result = data.copy()
    result['probability'] = 1 / (1 + np.exp(-np.clip(logit, -700, 700)))
    result['model_rank'] = result.probability.rank(ascending=False, method='first').astype(int)
    result['session_rank'] = result.sessions_30d.rank(ascending=False, method='first').astype(int)
    return result.sort_values('model_rank')
