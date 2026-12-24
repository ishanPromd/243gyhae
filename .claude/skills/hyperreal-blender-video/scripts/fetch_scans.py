"""Download Poly Haven surface scans (CC0) from a Hugging Face mirror. Existing files are skipped.
python fetch_scans.py OUTDIR name [name ...]      e.g. concrete_floor_worn_001 white_stucco_02 green_metal_rust
Gives <name>_diff_1k.jpg, _rough_1k.jpg, _nor_gl_1k.jpg, _disp_1k.png. Polyhaven.com is the original source."""
import os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = 'https://huggingface.co/datasets/hanshuo123i/polyhaven-textures-1k/resolve/main'
out, names = sys.argv[1], sys.argv[2:]; os.makedirs(out, exist_ok=True)
def get(j):
    n, m = j; f = f'{n}_{m}'; p = os.path.join(out, f)
    if os.path.exists(p) and os.path.getsize(p): return f, 'have'
    for k in range(6):
        try:
            d = urllib.request.urlopen(f'{B}/{n}/{f}', timeout=60).read()
            with open(p + '.part', 'wb') as h: h.write(d)
            os.replace(p + '.part', p); return f, 'ok'
        except urllib.error.HTTPError as e:
            err = e
            if e.code not in (429, 503): break
            w = e.headers.get('Retry-After', ''); time.sleep(min(int(w), 60) if w.isdigit() else 3 * 2 ** k)      # host asks us to slow down
        except OSError as e: err = e; time.sleep(2 * (k + 1))
    return f, f'FAILED {err}'
with ThreadPoolExecutor(3) as ex: res = list(ex.map(get, [(n, m) for n in names for m in ('diff_1k.jpg', 'rough_1k.jpg', 'nor_gl_1k.jpg', 'disp_1k.png')]))
for r in res: print(*r)
raise SystemExit(any(r[1].startswith('FAILED') for r in res))
