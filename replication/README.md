# Replicate the downside-tail estimates

Python 3.8 or newer, standard library only. No installation, network access or credentials. Commands below run from the repository root; use `python` instead of `python3` if appropriate. The inputs are **not** in this repository. See [sources, vintages and rights](../data/PROVENANCE.md).

## 1. Validate the release without raw data

~~~sh
python3 -B replication/test_hill.py
python3 -B replication/validate.py
~~~

The tests use synthetic data, including a geometric sequence of losses with analytically known Hill estimates at all four cutoffs. They exercise calendar mismatch, bad prices, French factor units, missing-value sentinels, ties, and post-return exclusions. The validator checks the two reference tables against line-ending-normalized checksums, row counts, and reported square-root cutoffs. Neither operation reproduces the historical estimates from market data.

## 2. Estimate a sample of your choice

* **Index:** a UTF-8 CSV with a header containing `Date,Close`. Dates are ISO `YYYY-MM-DD`, strictly increasing, one row per observed session, and Close is finite and positive. Use price-index closes, not adjusted total returns, an ETF or futures. Include the close before the first desired return. Other columns are ignored, not used to adjust prices.
* **French:** extract the original daily U.S. research factors CSV from the ZIP. Keep its header, including `Mkt-RF` and `RF`, daily `YYYYMMDD` dates and percent units. The program reads these fields by name; keeps the first dated return; rejects invalid rows, required-field missing sentinels and simple market returns ≤ −100%. A new source format warrants review, not silent conversion.

~~~sh
python3 -B replication/hill.py closes index.csv --start 1962-01-01 --end 2026-12-11 --sessions index-sessions.csv --allow-gap 1933-03-03:1933-03-15
python3 -B replication/hill.py french F-F_Research_Data_Factors_daily.csv --end 2026-10-30 --allow-gap 1933-03-03:1933-03-15
~~~

The optional sessions file has a `Date` header and the exact expected ISO dates **of the entire input** (including the base close for an index); use an independently sourced calendar appropriate to the instrument and period. The program stops on missing, extra or duplicate dates. Without this file it still rejects out-of-order data and gaps longer than seven calendar days, unless an exact pair is acknowledged. That length check **cannot** distinguish an isolated missing session from a holiday. Neither series is filled, interpolated, nor forced onto the other's calendar. Gap checks precede date selection. An allowed gap acknowledges the interval; it does not split it into synthetic daily returns.

The start and end are inclusive bounds on **return end dates**, not demands that a weekend or holiday be present. The JSON reports the actual first and last returns. Each chosen sample needs at least 200 returns (so the smallest percentage cutoff selects at least one loss), enough strictly negative returns, and a nondegenerate threshold at each cutoff.

## 3. Rebuild the frozen publication tables

Supply a sorted `index.csv` spanning at least the close on 1927-12-30 through 2026-12-11 and the French daily factors CSV covering 1926-07-01 through 2026-10-30. See the [provenance ledger](../data/PROVENANCE.md) for series construction. Name a fresh output directory; existing tables will not be overwritten.

~~~sh
python3 -B replication/rebuild.py --index index.csv --french F-F_Research_Data_Factors_daily.csv --out rebuilt
python3 -B replication/validate.py --rebuilt rebuilt
~~~

The rebuild trims the input to each vintage's endpoints and verifies its **entire sequence of observed dates** against the retained date fingerprint. This catches a one-session omission or substitution; it does not certify exchange-calendar completeness or unchanged prices. It then computes every estimate from the supplied observations. The second command compares each regenerated table with its released counterpart: labels, order, dates and counts must be exact; absolute tolerance for floating-point estimates and thresholds is 1e−10. Using a later revised history may fail even with identical dates. Don't edit observations to force agreement: use the generic calculator and report the vintage difference instead.

## Estimator and output dictionary

For index closing prices, the return dated *t* is ln(Pₜ/Pₚᵣₑᵥ); for French, it is log1p[(Mkt−RF + RF)/100]. Compute these once, then select return dates. In particular, excluding 1929–39 does **not** invent a return across eleven years. No demeaning, volatility scaling, or time aggregation. Let *n* count **all** selected returns, positive and zero included. Rank strictly negative-return magnitudes X₁ ≥ X₂ ≥ … > 0. The reported survival exponent is

> α̂ = k / Σᵢ₌₁ᵏ ln(Xᵢ/Xₖ₊₁).

It is the reciprocal of the Hill estimate of the extreme-value index, not a density exponent. We report floor(√n) and floor(0.005n), floor(0.01n), floor(0.02n). A loss equal to the threshold contributes zero log excess. Counts of which dates enter the top k break ties in favor of later dates; α̂ is unchanged. Thresholds are **unscaled natural-log loss magnitudes**, not percentage simple returns.

| Released table | Contents |
|---|---|
| [expanding_comparable.csv](../data/expanding_comparable.csv) | 419 fixed-start annual fits, each ending on its recorded last observation; 2026 is partial. Five series: index from 1928 or 1962, French from 1926, 1928 or 1962. The original post-1962 index series first reports in 1971 but includes all returns from 1962. Other paths begin with the first year reaching 200 returns (1927 for the 1926 French start). |
| [sample_dependence.csv](../data/sample_dependence.csv) | 11 sample definitions: different starts, prelaunch and live-only samples, Depression exclusion, same-date cross-series comparisons and respective terminal dates. The cutoff columns are alternative estimates on the same returns, not confidence bounds. |

Both tables give series identifier, actual first and last **return** date, n, square-root k and four estimates. The sensitivity table adds the square-root **(k+1)-st** loss threshold, counts of top-k return dates before 1957-03-04 and during 1929–39, and the number of all return dates in 1929–39. For French, the prelaunch count is purely a calendar comparison. `GSPC_pure_live` starts 1957-03-05: both ends of every price change are on or after launch. The return on launch day itself belongs to neither this sample nor the predecessor-only sample. `GSPC_1940` starts with the first return ending in 1940, not the second close of the year.

## Replication result

An offline run on the retained source extracts rebuilt all **419 + 11** rows. Every date and count matched; the largest absolute numerical difference from the archived tables was **zero** on Python 3.14.3. Three unrounded terminal checks:

| Series and return dates | n | k | α̂ |
|---|---:|---:|---:|
| Index, 1928-01-03 to 2026-12-11 | 24,854 | 157 | 3.0858129063879938 |
| Index, 1962-01-02 to 2026-12-11 | 16,346 | 127 | 2.9055089408842347 |
| French, 1926-07-01 to 2026-10-30 | 26,360 | 162 | 2.963944241084457 |

The long index estimate rises rather than falls at the square-root cutoff when the early history is added. But at the 1% cutoff it falls (3.041 to 2.883). In the long sample, 91 of 157 selected losses end in 1929–39, although those years supply only 2,745 of 24,854 returns. Nested annual points are not independent draws. Neither a value near three nor a change toward two identifies a limiting population exponent, infinite variance, or a causal feedback mechanism.
