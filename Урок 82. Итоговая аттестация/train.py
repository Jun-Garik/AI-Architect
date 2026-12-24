import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score

from model import ROOT, FIELDS, features, rank

data = pd.read_csv(ROOT / 'data/notifications.csv.gz', parse_dates=['sent_at_msk'])
cut = 56752
time = data.sent_at_msk
assert time.is_monotonic_increasing
train = data[time < time.iloc[cut] - pd.Timedelta(days=1)]
test = data.iloc[cut:].copy()
print('Обучение:', len(train), 'Проверка:', len(test))

x = features(train)
scale = StandardScaler()
model = LogisticRegression(max_iter=1000)
model.fit(scale.fit_transform(x), train.opened)
params = dict(columns=list(x), mean=scale.mean_.tolist(), scale=scale.scale_.tolist(),
              weights=model.coef_[0].tolist(), intercept=float(model.intercept_[0]))
(ROOT / 'model.json').write_text(json.dumps(params, indent=2), encoding='utf-8')

test.to_csv(ROOT / 'data/demo.csv.gz', index=False, compression='gzip')
test[FIELDS].head(100).to_csv(ROOT / 'example.csv', index=False)
scored = rank(test).sort_index()
expected = model.predict_proba(scale.transform(features(test)[x.columns]))[:, 1]
np.testing.assert_allclose(scored.probability, expected, atol=1e-12)
limit = len(test) // 5
for column in ['session_rank', 'model_rank']:
    selected = scored[scored[column] <= limit]
    print(column, len(selected), selected.opened.sum(), f'{selected.opened.mean():.2%}')
print('ROC-AUC', roc_auc_score(test.opened, expected), 'AP', average_precision_score(test.opened, expected))

# Для сравнения нужны только оценки на тех же проверочных строках.
history = ['opens', 'opens_30d', 'days_since_open', 'mature_sent', 'past_rate']
comparison = test[['row_id']].copy()
x_test = features(test).reindex(columns=x.columns, fill_value=0)
for version, columns in [('base', x.drop(columns=history).columns), ('history', x.columns)]:
    scaler = StandardScaler()
    a = scaler.fit_transform(x[columns])
    b = scaler.transform(x_test[columns])
    if version == 'base':
        simple = LogisticRegression(max_iter=1000)
        simple.fit(a, train.opened)
        comparison['logistic_base'] = simple.predict_proba(b)[:, 1]

    boost = HistGradientBoostingClassifier(max_leaf_nodes=15, min_samples_leaf=100,
                                          max_iter=100, early_stopping=False, random_state=42)
    boost.fit(a, train.opened)
    comparison['boost_' + version] = boost.predict_proba(b)[:, 1]

comparison.to_csv(ROOT / 'data/comparison.csv.gz', index=False)
