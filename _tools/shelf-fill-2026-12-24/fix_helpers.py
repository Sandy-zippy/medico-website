import re
def renumber(s):
    nums = sorted({int(x) for x in re.findall(r'aria-label="Open photo (\d+) of \d+"', s)})
    if not nums: return s
    mp = {o: k + 1 for k, o in enumerate(nums)}; tot = len(nums)
    s = re.sub(r'aria-label="Open photo (\d+) of \d+"', lambda m: 'aria-label="Open photo %d of %d"' % (mp.get(int(m.group(1)), int(m.group(1))), tot), s)
    s = re.sub(r'(alt="[^"]*?, photo )(\d+)"', lambda m: m.group(1) + str(mp.get(int(m.group(2)), int(m.group(2)))) + '"', s)
    return s

def dedupe_pv(s):
    def fx(m):
        seen, out = set(), []
        for p in m.group(1).split('|'):
            if p not in seen: seen.add(p); out.append(p)
        return 'data-pv="%s"' % '|'.join(out)
    return re.sub(r'data-pv="([^"]*)"', fx, s)

