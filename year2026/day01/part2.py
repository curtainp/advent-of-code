from collections import Counter
import sys

with open(sys.argv[1], 'r') as f:
    data = list(map(str.strip, f.readlines()))

ct = Counter(data)

result = 1

for (val, _) in ct.most_common()[-3:]:
    result *= int(val)

print(result)
