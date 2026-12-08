import urllib.request, json

def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'curl/8.0'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode('utf-8'))

# Sample 3 recent live blocks (979256-979258) from mempool.space to measure realized input weights for >=1 BTC inputs
blks = get_json('https://mempool.space/api/v1/blocks/979258')
print('Sampled blocks:', [(b['height'], b['tx_count'], b['weight']) for b in blks[:3]])

by_type = {}
ge1_wus = []
ge1_vals = []
all_inps = 0

for b in blks[:2]:
    bh = b['id']
    # Fetch first 100 txs (4 pages of 25) per block
    for start in [0, 25, 50, 75]:
        txs = get_json(f'https://mempool.space/api/block/{bh}/txs/{start}')
        for tx in txs:
            if tx['vin'][0].get('is_coinbase'): continue
            # Per-input weight estimate: (tx.weight - overhead - outputs) / n_vin when homogeneous, OR exact witness+scriptSig
            for vin in tx['vin']:
                po = vin.get('prevout') or {}
                val = po.get('value', 0)
                st = po.get('scriptpubkey_type', 'unknown')
                ss_len = len(vin.get('scriptsig', '')) // 2
                wit = vin.get('witness') or []
                wit_len = (1 + sum((1 if len(w)//2 < 253 else 3) + len(w)//2 for w in wit)) if wit else 0
                ss_vi = 1 if ss_len < 253 else 3
                inp_wu = (36 + 4 + ss_vi + ss_len) * 4 + wit_len
                all_inps += 1
                if val >= 100_000_000:  # >= 1 BTC
                    ge1_wus.append(inp_wu)
                    ge1_vals.append(val)
                    by_type.setdefault(st, []).append((inp_wu, val))

tot_val = sum(ge1_vals)
vw_wu = sum(w * v for w, v in zip(ge1_wus, ge1_vals)) / tot_val if tot_val else 0
print(f'\nScanned {all_inps} inputs across 200 live txs in blocks 979,257-979,258:')
print(f'  >= 1 BTC inputs: n={len(ge1_wus)}, total={tot_val/1e8:,.2f} BTC, unweighted avg={sum(ge1_wus)/len(ge1_wus):.1f} WU, value-weighted avg={vw_wu:.1f} WU (Presidio Table 1 = 464 WU)')
for st, items in sorted(by_type.items(), key=lambda kv: -sum(v for _, v in kv[1])):
    ws = [w for w, _ in items]
    vs = [v for _, v in items]
    print(f'  {st:16s}: n={len(items):3d} | val={sum(vs)/1e8:9.2f} BTC | avg={sum(ws)/len(ws):6.1f} WU | min={min(ws):4d} | max={max(ws):4d}')
