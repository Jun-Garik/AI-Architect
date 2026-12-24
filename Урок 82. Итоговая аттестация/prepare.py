from pathlib import Path
from collections import defaultdict
from bisect import bisect_left
import tarfile
import pandas as pd

out = Path(__file__).resolve().parent
root = out.parents[0]
source = root / 'local/notification_features.csv'
d = pd.read_csv(root / 'Урок 70. Промежуточная аттестация №2/data/development.csv')
original = pd.read_csv(source, usecols=['notification_id', 'user_id', *d.columns[1:-1]], nrows=len(d))
pd.testing.assert_frame_equal(original[d.columns[1:-1]], d.iloc[:, 1:-1])
with tarfile.open(root / 'local/mobile_app.tar') as archive:
    raw = pd.read_csv(archive.extractfile('5261.dat'), sep='\t', header=None,
                      names=['notification_id','user_id','kind','sent','event'], na_values=r'\N')
events = original[['notification_id','user_id']].merge(
    raw.dropna(subset=['sent']), on=['notification_id','user_id'], validate='one_to_one', how='left')
sent = pd.to_datetime(d.sent_at_msk)
assert sent.is_monotonic_increasing
assert pd.to_datetime(events.sent).dt.tz_localize(None).equals(sent)
opened = pd.to_datetime(events.event).dt.tz_localize(None)
assert opened.notna().eq(d.opened).all()
assert (opened - sent).dropna().between(pd.Timedelta(0), pd.Timedelta(days=1)).all()

# Список событий упорядочен по времени открытия, даже если ответы пришли в другом порядке.
prior = defaultdict(list)
for user, moment in zip(events.user_id, opened):
    if pd.notna(moment):
        prior[user].append(moment)
for times in prior.values():
    times.sort()

day = pd.Timedelta(days=1)
dispatches = defaultdict(list)
history = []
for user, now in zip(events.user_id, sent):
    times = prior[user]
    count = bisect_left(times, now)
    recent = count - bisect_left(times, now - 30 * day)
    age = (now - times[count-1]) / day if count else 366
    # В доле учитываем отправки, по которым прошли полные сутки.
    mature = bisect_left(dispatches[user], now - day)
    history.append((count, recent, age, mature))
    dispatches[user].append(now)

extra = ['opens', 'opens_30d', 'days_since_open', 'mature_sent']
d[extra] = history
responded = defaultdict(list)
for user, moment, label in zip(events.user_id, sent, d.opened):
    if label:
        responded[user].append(moment)
d['past_rate'] = [(bisect_left(responded[u], t-day) + 1)/(n+2)
                  for u,t,n in zip(events.user_id, sent, d.mature_sent)]
extra.append('past_rate')
d.to_csv(out / 'data' / 'notifications.csv.gz', index=False, compression='gzip')
