from pathlib import Path
from check import inspect, ratio

source=Path('site/index.html').read_text()
assert ratio('#000','white') == 21
assert ratio('#fff','white') == 1
assert len(inspect(source)) == 10
assert all(x['pass'] for x in inspect(source))
poor=inspect(source.replace('#855700','#d2cec6'))
assert [x['pair'] for x in poor if not x['pass']]==['status label']
print('5 contrast checks passed')
