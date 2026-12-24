from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score

out = Path(__file__).resolve().parent
d = pd.read_csv(out.parent / 'data/notifications.csv.gz')
sent = pd.to_datetime(d.sent_at_msk)
assert sent.is_monotonic_increasing
day = pd.Timedelta(days=1)
extra = ['opens', 'opens_30d', 'days_since_open', 'mature_sent', 'past_rate']
base = ['sessions_30d','sent_7d','tenure_days','send_hour_msk']
x = pd.get_dummies(d[base + ['notification_type'] + extra], dtype=float)
# Границы считаю от всей выгрузки первой аттестации. В таблице только первые 80%.
total = 94588
cut = int(total * 0.6)
assert cut + int(total * 0.2) == len(d)
train = sent < sent.iloc[cut] - day
test = d.index >= cut
y = d.opened[test].to_numpy()
k = len(y)//5
print(train.sum(),len(y),sent.iloc[cut],sent.iloc[-1],y.mean(),(d.opens[test]>0).sum())
scores = {'Сессии': d.sessions_30d[test].to_numpy()}
for suffix, features in [('без истории', x.drop(columns=extra)), ('с историей', x)]:
    scale = StandardScaler()
    a = scale.fit_transform(features[train])
    b = scale.transform(features[test])
    for name, model in [('Логистическая регрессия', LogisticRegression(max_iter=1000)),
                        ('Бустинг', HistGradientBoostingClassifier(max_leaf_nodes=15,
                                min_samples_leaf=100, max_iter=100, early_stopping=False, random_state=42))]:
        model.fit(a, d.opened[train])
        scores[name+' '+suffix] = model.predict_proba(b)[:,1]

rows = []
for name, score in scores.items():
    chosen = np.argsort(-score, kind='stable')[:k]
    rows.append([name,k,y[chosen].sum(),100*y[chosen].mean(),roc_auc_score(y,score),
                 average_precision_score(y,score)])
result = pd.DataFrame(rows, columns=['Способ','Отправок','Открытий','Доля, %','ROC-AUC','AP'])
print(result.to_string(index=False))
result.to_csv(out/'results.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
check = d.loc[test,['row_id','sent_at_msk','opened',*extra]].copy()
for name, score in scores.items():
    check[name] = score
check.to_csv(out/'scores.csv', index=False, encoding='utf-8-sig')

# Проверяем, повторяется ли результат при переносе даты обучения.
periods = []
edges = [int(total * 0.4), int(total * 0.5), cut, cut + len(y)//2, len(d)]
for left, right in zip(edges, edges[1:]):
    before = sent < sent.iloc[left] - day
    window = d.iloc[left:right]
    scale = StandardScaler()
    model = LogisticRegression(max_iter=1000)
    model.fit(scale.fit_transform(x[before]), d.opened[before])
    prob = model.predict_proba(scale.transform(x.iloc[left:right]))[:,1]
    limit = len(window)//5
    rule = window.sessions_30d.nlargest(limit).index
    ranked = window.index[np.argsort(-prob, kind='stable')[:limit]]
    periods.append([sent.iloc[left], sent.iloc[right-1], limit,
                    d.opened[rule].sum(), d.opened[ranked].sum()])
pd.DataFrame(periods, columns=['Начало','Конец','Лимит','Сессии','Регрессия с историей']).to_csv(
    out/'periods.csv',index=False,encoding='utf-8-sig')
