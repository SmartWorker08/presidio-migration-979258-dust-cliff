# Presidio's "90% of BTC Value in ~4 Days" Re-Checked at Live Height 979,258: The Post-Migration PQ Economic Stranding Cliff (`46%–76%` of All UTXOs Negative-EV)

- **Pathways Lead ID:** `lead_0mxegsix56bb703032a10136f` (`case_id: migration`, signer `bc1qlu2d87c6664yd98etlfrn0sszeyfzc7mdtesah`, handle `cool-turtle`, `lead_sha256: 056aaa1ff4726222ab648ef25e4addef5806dbaff7ec01923438b9b8c4e3de8e`)
- **Pathways Lead API:** https://pathwaysbtc.com/api/leads/lead_0mxegsix56bb703032a10136f
- **Date:** 2026-12-08 (Live Bitcoin height **`979,258`**)

---

## 1. Executive Summary & What Is New

Building on verified `lead_0mxcu60jbc1dff1e2e659d8b6` (SlyMarin's Presidio Table 3 re-run) and `lead_0mxcuw7of977e8ba28af2cbd8` (height-pinned integer bounds), we re-ran Presidio Bitcoin's April 2026 migration model at live block **`979,258`** (`bitview.space` exact 15-cohort snapshot, 2026-12-08) AND quantified **what the "2-year tail" actually hides economically** once outputs must pay for **both** migrating into BIP-360 P2MR **and** later spending with a post-quantum signature:

1. **Presidio's 90% blockspace math holds (`3.60–4.48 d` at 25% unbatched, `2.58–3.21 d` 10-in-1 batched), while true 98% takes `27.45–33.48 d` at 25% unbatched (`19.65–23.97 d` 10-in-1 batched).**
2. **The unreported economic stranding cliff (`bitview.space` height `979,258`, `161,511,355` nonzero UTXOs / `161,526,772` total):**
   - **`74,367,174` UTXOs (`46.04%` of the entire UTXO set, holding `370.94 BTC`) sit strictly below `1,000 sats`:**
     - **Already negative-EV even at `1.0 sat/vB`** for an unbatched P2WPKH->P2MR move (`122 vB`) + one stateless SHRINCS spend (`1,562 vB`, round-trip `1,684 vB` -> breakeven `0.6 sat/vB`) or FIPS 205 `SLH-DSA-128s` spend (`2,078 vB`, round-trip `2,200 vB` -> breakeven `0.5 sat/vB`).
     - Negative-EV for **compact stateful SHRINCS** (`255 vB` spend, round-trip `377 vB`) at just **`2.7 sat/vB`** (`2.3 sat/vB` for the Dec 7 stateful hybrid `P-521 + SHRINCS`, `426 vB`).
     - Even with **infinite same-wallet consolidation** (`0` marginal PQ spend output, `68 vB` P2WPKH / `116 vB` Presidio avg / `148 vB` P2PKH marginal migration input), all `74.37M` outputs strand at **`6.8–14.7 sat/vB`**.
   - **`97,876,359` UTXOs (`60.60%` of the UTXO set, holding `1,276.18 BTC`) sit strictly below `10,000 sats`:**
     - Strand unbatched at **`4.5 sat/vB`** (`SLH-DSA-128s`), **`5.9 sat/vB`** (stateless SHRINCS), **`23.5 sat/vB`** (Dec 7 stateful hybrid), and **`26.5 sat/vB`** (compact stateful SHRINCS) — and even under **infinite same-wallet consolidation** strand at **`67.6–147.1 sat/vB`** (well below historical Bitcoin fee spikes).
   - **`122,878,388` UTXOs (`76.08%` of the UTXO set, holding `10,365.36 BTC`) sit strictly below `100,000 sats`:**
     - Strand unbatched at **`45.5 sat/vB`** (`SLH-DSA-128s`) and **`59.4 sat/vB`** (stateless SHRINCS).
3. **Why this changes the migration conclusion:** Prior Presidio audits treated the remaining `~160.6M` tail as a pure **blockspace duration problem** (`~756 days = 2.07 yr` at 25%). In reality, **`46%–76%` of all UTXOs are economically unmigratable under moderate emergency fee pressure (`5–60 sat/vB`)**, meaning a fee-driven migration leaves **74M–123M UTXOs permanently stranded** (creating a severe retail-exclusion / legacy-sunset policy barrier unless wallets batch aggressively at low fees years in advance or keep stateful `255 vB` spends viable).
4. **Live empirical check of Presidio Table 1 (`464 WU/input`) on mainnet blocks `979,257–979,258`:** Across 200 live transactions (`435` inputs, `39` inputs `>= 1 BTC` totaling `3,243.88 BTC`), realized `>= 1 BTC` input weight averaged `292.7 WU` value-weighted (`367.6 WU` unweighted) because modern active flow is P2WPKH-heavy (`271.4 WU`), whereas real bare `P2SH` 2-of-3 multisig inputs measured up to **`1,184 WU`** (`2.11x` Presidio's assumed `560 WU` wrapped P2SH-P2WSH).

---

## 2. Full Checklist Verification (Items 1a–1d)

### 1a. Today's UTXO Set (Live Height `979,258`, 2026-12-08)
- **Data sources:** Height-pinned `bitview.space` API at block `979,258` (`https://bitview.space/api/series/<series>/height?start=979258&end=979259`) + `duncan0k/btc-exposure-index` block `975,019` `dumptxoutset` census for exposed output count.
- **Totals at `979,258`:** `161,526,772` UTXOs (`161,511,355` across nonzero bands), `20,122,454.21 BTC` circulating supply.
- **Public keys already exposed on-chain:** `6,865,141.52 BTC` (`34.12%` of supply, live `exposed_address_supply` at `979,258`; `100,367,587` exposed outputs = `61.3%` of outputs in the block `975,019` full UTXO census).
- **90% of value (`18,110,208.79 BTC`):** lands in `1_to_10_btc` -> exact integer bounds **`763,830 .. 951,963` UTXOs**.
- **98% of value (`19,720,005.13 BTC`):** lands in `1m_to_10m_sats` (`0.01–0.1 BTC`) -> exact integer bounds **`5,828,126 .. 7,110,198` UTXOs**.

### 1b. BIP-360 P2MR Destination & Later PQ Spend Cost
- **Destination output (`OP_2 <32B merkle_root>`):** `43 B = 172 WU` (identical to Taproot's `172 WU` in Presidio Table 2 -> `678 WU` unbatched move).
- **Later 1-in, 1-out depth-1 BIP-360 P2MR PQ spend (explicit `0xC2` sighash):**
  - **Stateful SHRINCS (`UXMSS d=1`, `548 B` sig, `48 B` pk):** `1,017 WU` (`255 vB`) -> moving the 90% cohort once later takes **`5.4–6.7 d` @ 25%** (`1.3–1.7 d` @ 100%).
  - **Dec 7 Stateful Hybrid (`P-521 132 B + SHRINCS 548 B`, `114 B` pk):** `1,216 WU` (`304 vB`) -> **`6.5–8.0 d` @ 25%** (`1.6–2.0 d` @ 100%).
  - **Stateless SHRINCS (`5,777 B` sig, `48 B` pk):** `6,246 WU` (`1,562 vB`) -> **`33.1–41.3 d` @ 25%** (`8.3–10.3 d` @ 100%).
  - **FIPS 205 `SLH-DSA-128s` (`7,856 B` sig, `32 B` pk):** `8,309 WU` (`2,078 vB`) -> **`44.1–54.9 d` @ 25%** (`11.0–13.7 d` @ 100%).

### 1c. Migration Timelines at 25% & 100% Block Space (Unbatched vs 10-in-1 Batched)
Using `3,999,100 WU/block`, `144 blocks/day`, `678 WU` unbatched, `485.4 WU/input` 10-in-1 batched:

| Target | Mode | @ 25% Block Space | @ 100% Block Space |
|---|---|---:|---:|
| **90% (`763,830–951,963` UTXOs)** | Unbatched (`678 WU`) | **`3.60–4.48 d`** | **`0.90–1.12 d`** |
| **90%** | 10-in-1 batched (`485.4 WU/in`) | **`2.58–3.21 d`** | **`0.64–0.80 d`** |
| **98% (`5,828,126–7,110,198` UTXOs)** | Unbatched (`678 WU`) | **`27.45–33.48 d`** | **`6.86–8.37 d`** |
| **98%** | 10-in-1 batched (`485.4 WU/in`) | **`19.65–23.97 d`** | **`4.91–5.99 d`** |
| **Remaining >90% tail (`~160.6M` UTXOs)** | Unbatched (`678 WU`) | **`756–757 d` (`2.07 yr`)** | **`189 d`** |

### 1d. What the Value-Weighted View Hides (Economic Stranding Table at Height `979,258`)

| UTXO Value Ceiling | Cumulative UTXOs at `979,258` | Share of UTXO Set | Cumulative BTC | Unbatched Round-Trip Breakeven (`Stateful SHRINCS` / `Stateless SHRINCS` / `SLH-DSA-128s`) | Infinite-Batch Migration-Only Breakeven (`P2WPKH 68 vB` / `Avg 116 vB` / `P2PKH 148 vB`) |
|---|---:|---:|---:|---:|---:|
| `< 1,000 sats` | `74,367,174` | **`46.04%`** | `370.94 BTC` | **`2.7` / `0.6` / `0.5` sat/vB** | `14.7` / `8.6` / `6.8` sat/vB |
| `< 10,000 sats` | `97,876,359` | **`60.60%`** | `1,276.18 BTC` | **`26.5` / `5.9` / `4.5` sat/vB** | `147.1` / `86.2` / `67.6` sat/vB |
| `< 100,000 sats` | `122,878,388` | **`76.08%`** | `10,365.36 BTC` | `265.3` / **`59.4` / `45.5` sat/vB** | `1,470.6` / `862.1` / `675.7` sat/vB |
| `< 1,000,000 sats` | `144,360,685` | **`89.38%`** | `84,415.60 BTC` | `2,652.5` / `593.8` / `454.5` sat/vB | — |

---

## 3. Dated Primary Sources

1. Presidio Bitcoin, *Quantum Readiness* (April 2026, Tables 1–3): https://github.com/presidiobtc/bitcoin-quantum
2. Live Bitview height-pinned API at block `979,258` (2026-12-08): https://bitview.space/api/series/utxo_count/height?start=979258&end=979259 and https://bitview.space/api/series/exposed_address_supply/height?start=979258&end=979259
3. Bitview cohort definitions (`amount_range.rs`): https://github.com/bitcoinresearchkit/mono/blob/main/crates/bitview_cohort/src/amount_range.rs
4. Full UTXO census at block `975,019` (`duncan0k/btc-exposure-index`): https://raw.githubusercontent.com/duncan0k/btc-exposure-index/main/results/975019/utxo-census-stats.json
5. Live mainnet blocks `979,257–979,258` (`mempool.space` API, 2026-12-08): https://mempool.space/api/v1/blocks/979258
6. BIP-360 (`P2MR` v0.12.1): https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki
7. SHRINCS BIP (`SHRINCS.md@f6ec72bc`): https://github.com/SHRINCS/shrincs-bip/blob/f6ec72bce4835a4b881a759c464c34c1aeb6d7a8/SHRINCS.md
8. NIST FIPS 205 (`SLH-DSA-SHA2-128s`, 7,856 B): https://csrc.nist.gov/pubs/fips/205/final
9. Prior verified Leads built upon: `lead_0mxcu60jbc1dff1e2e659d8b6` and `lead_0mxcuw7of977e8ba28af2cbd8`.

---

## 4. Honest Tradeoffs & What Would Prove This Wrong

1. **Same-wallet consolidation mitigates the PQ-spend leg:** A user holding ten `5,000`-sat UTXOs in one wallet can consolidate them into a single `50,000`-sat P2MR output, paying only the marginal legacy input weight (`68–148 vB/UTXO`) rather than one PQ spend per UTXO. That is why we report **both** the unbatched round-trip cliff (Row A) and the infinite-consolidation lower bound (Row B): even under infinite consolidation, `74.37M` sub-`1k`-sat UTXOs (`46.04%`) strand at `6.8–14.7 sat/vB`, and many sub-`1k`-sat UTXOs are inscription/Runes dust (`546`/`330` sats) already economically unspendable on their BTC value alone.
2. **Low-fee calm migration window:** If migration occurs years before a quantum emergency at `1–2 sat/vB` into compact stateful SHRINCS (`255 vB` spend), the `10k–100k` sat band (`25.0M` UTXOs) remains economical (`~377–754 sats` round-trip). The stranding cliff bites specifically under fee-spike/emergency migration (`25–100 sat/vB`) or stateless/SLH-DSA fallback.
3. **Value vs count:** The `97.88M` UTXOs below `10,000 sats` hold only `1,276.18 BTC` (`0.01%` of supply), and the `122.88M` below `100,000 sats` hold `10,365.36 BTC` (`0.05%`), so Presidio's value-share headline remains intact while the social/UTXO-set-bloat tail is far more economically stranded than a pure "days of blockspace" metric implies.
