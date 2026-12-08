#!/usr/bin/env python3
"""
Reproducible block-979,258 audit of Presidio Bitcoin's "90% of BTC value in ~4 days"
migration estimate + post-migration BIP-360 P2MR / SHRINCS / SLH-DSA economic stranding cliff.
Uses height-pinned bitview.space cohort data saved at block 979,258 (2026-12-08).
"""
import json, math, os

WAVE6 = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(WAVE6, 'bitview_979258.json'), encoding='utf-8'))

H = DATA['height']
TOT_UTXOS = DATA['tot_utxos']
TOT_BTC = DATA['tot_btc']
EXP_BTC = DATA['exp_btc']
BANDS = DATA['bands']
SUM_C = sum(r['count'] for r in BANDS)
SUM_B = sum(r['btc'] for r in BANDS)

BLK_WU = 3_999_100  # Presidio Table 3 usable capacity (4,000,000 - 900 WU coinbase/header)
BLKS_PER_DAY = 144

# Exact weights
PRESIDIO_IN_WU = 464       # Table 1 value-weighted input
FIXED_TX_WU = 214          # Table 2 (40 header + 172 P2MR output + 2 segwit marker/flag)
UNBATCHED_WU = PRESIDIO_IN_WU + FIXED_TX_WU  # 678 WU (169.5 vB)
BATCH10_WU_PER_IN = (10 * PRESIDIO_IN_WU + FIXED_TX_WU) / 10  # 485.4 WU/in
BATCH50_WU_PER_IN = (50 * PRESIDIO_IN_WU + FIXED_TX_WU) / 50  # 468.3 WU/in

# Exact BIP-360 P2MR 1-in, 1-out PQ spend weights (depth-1 Merkle tree, explicit 0xC2 sighash)
# Base: version(4)+vin(1)+outpoint(36)+scriptSig(1)+seq(4)+vout(1)+out(43)+locktime(4) = 94 B = 376 WU + 2 WU segwit = 378 WU
# Witness: count(1) + varint(sig+1) + (sig+1) + leaf_script(1+1+1+pk+1) + ctrl(1+1+32=34)
def p2mr_1in1out_wu(sig_b, pk_b):
    elem = sig_b + 1
    sig_vi = 3 if elem >= 253 else 1
    push_ov = 2 if (pk_b + 1) > 75 else 1
    leaf_scr = 1 + push_ov + (pk_b + 1) + 1  # varint + push + flag||pk + OP_CHECKSIG
    wit = 1 + sig_vi + elem + leaf_scr + 34
    return 378 + wit

PQ_SCHEMES = [
    ("P2MR + Stateful SHRINCS (UXMSS d=1, 548 B)", p2mr_1in1out_wu(548, 48)),
    ("P2MR + Stateful Hybrid P-521+SHRINCS (680 B)", p2mr_1in1out_wu(132 + 548, 66 + 48)),
    ("P2MR + Stateless SHRINCS (5,777 B)", p2mr_1in1out_wu(5777, 48)),
    ("P2MR + FIPS 205 SLH-DSA-128s (7,856 B)", p2mr_1in1out_wu(7856, 32)),
]

def days_needed(n_utxos, wu_per_utxo, share):
    return (n_utxos * wu_per_utxo) / (BLK_WU * share * BLKS_PER_DAY)

print(f"=== LIVE BITVIEW HEIGHT {H} (2026-12-08) PRESIDIO RE-CHECK & ECONOMIC STRANDING AUDIT ===")
print(f"Total UTXOs: {TOT_UTXOS:,} (band sum {SUM_C:,}) | Supply: {TOT_BTC:,.2f} BTC | Exposed: {EXP_BTC:,.2f} BTC ({100*EXP_BTC/TOT_BTC:.2f}%)")

# 1. Exact 90% and 98% bounds
targets = {}
for pct in (0.90, 0.98):
    t_btc = pct * SUM_B
    cum_b, cum_c = 0.0, 0
    for r in reversed(BANDS):
        if cum_b + r['btc'] >= t_btc:
            need_sats = round((t_btc - cum_b) * 1e8)
            S_sats = round(r['btc'] * 1e8)
            n, lo, hi = r['count'], r['lo'], r['hi'] - 1
            k_min = math.ceil(need_sats / hi)
            while k_min < n and min(k_min * hi, S_sats - (n - k_min) * lo) < need_sats:
                k_min += 1
            k_max = math.ceil(need_sats / (S_sats / n))
            targets[pct] = (cum_c + k_min, cum_c + k_max, r['name'])
            print(f"  {int(pct*100)}% value ({t_btc:,.2f} BTC) in {r['name']}: exact integer bounds = {cum_c+k_min:,} .. {cum_c+k_max:,} UTXOs")
            break
        cum_b += r['btc']
        cum_c += r['count']

# 2. Migration timelines (25% and 100%, unbatched vs 10x batched)
print("\n=== MIGRATION TIMELINES AT HEIGHT 979,258 (678 WU unbatched / 485.4 WU 10-in-1 batched) ===")
for pct, (n_lo, n_hi, _) in targets.items():
    for mode, wu in [("Unbatched (678 WU)", UNBATCHED_WU), ("10-in-1 batched (485.4 WU/in)", BATCH10_WU_PER_IN)]:
        d25_lo, d25_hi = days_needed(n_lo, wu, 0.25), days_needed(n_hi, wu, 0.25)
        d100_lo, d100_hi = days_needed(n_lo, wu, 1.00), days_needed(n_hi, wu, 1.00)
        print(f"  {int(pct*100)}% | {mode:30s}: @25% = {d25_lo:5.2f}-{d25_hi:5.2f} d | @100% = {d100_lo:5.2f}-{d100_hi:5.2f} d")

tail_lo = SUM_C - targets[0.98][1]
tail_hi = SUM_C - targets[0.90][0]
print(f"  Remaining >90% tail ({SUM_C - targets[0.90][1]:,}..{tail_hi:,} UTXOs): @25% unbatched = {days_needed(SUM_C - targets[0.90][1], UNBATCHED_WU, 0.25):.0f}-{days_needed(tail_hi, UNBATCHED_WU, 0.25):.0f} days ({days_needed(SUM_C - targets[0.90][1], UNBATCHED_WU, 0.25)/365:.2f} yr)")

# 3. Later PQ spend cost of the migrated 90% cohort (exact BIP-360 P2MR)
print("\n=== LATER FIRST PQ SPEND OF THE MIGRATED 90% COHORT (BIP-360 P2MR 1-IN 1-OUT) ===")
n90_lo, n90_hi, _ = targets[0.90]
for label, wu in PQ_SCHEMES:
    vb = (wu + 3) // 4
    print(f"  {label:46s}: {wu:4d} WU ({vb:4d} vB) | 90% cohort @25% = {days_needed(n90_lo, wu, 0.25):5.1f}-{days_needed(n90_hi, wu, 0.25):5.1f} d | @100% = {days_needed(n90_lo, wu, 1.0):4.1f}-{days_needed(n90_hi, wu, 1.0):4.1f} d")

# 4. ECONOMIC STRANDING CLIFF AT HEIGHT 979,258
print("\n=== ECONOMIC STRANDING CLIFF (NEGATIVE-EV TAIL AT LIVE HEIGHT 979,258) ===")
cum_c, cum_b = 0, 0.0
cum_below = {}
for r in BANDS:
    cum_c += r['count']
    cum_b += r['btc']
    cum_below[r['hi']] = (cum_c, cum_b)

for thresh in [1_000, 10_000, 100_000, 1_000_000]:
    c, b = cum_below[thresh]
    print(f"  < {thresh:>9,d} sats ({thresh/1e8:7.5f} BTC): {c:11,d} UTXOs ({100*c/SUM_C:5.2f}%) | {b:9,.2f} BTC ({100*b/SUM_B:4.2f}%)")

print("\nBreakeven fee rate (sat/vB) where round-trip fee >= band ceiling:")
print("  (A) Unbatched P2WPKH->P2MR move (122 vB) + 1 P2MR PQ spend:")
for label, wu in PQ_SCHEMES:
    rt = 122 + (wu + 3) // 4
    print(f"    {label:46s} | rt={rt:4d} vB -> <1k @ {1000/rt:4.1f} | <10k @ {10000/rt:5.1f} | <100k @ {100000/rt:5.1f} sat/vB")

print("  (B) Infinite same-wallet consolidation lower bound (migration input ONLY, 0 marginal PQ spend):")
for in_label, in_vb in [("P2WPKH marginal input (68 vB)", 68), ("Presidio avg marginal input (116 vB)", 116), ("P2PKH marginal input (148 vB)", 148)]:
    print(f"    {in_label:46s} -> <1k @ {1000/in_vb:4.1f} | <10k @ {10000/in_vb:5.1f} | <100k @ {100000/in_vb:6.1f} sat/vB")
