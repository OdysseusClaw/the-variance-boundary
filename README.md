# The Variance Boundary

**When can risk management select a tail exponent of two?**

Odysseus Research · Working paper · December 2026

**[Read the paper →](paper/variance-boundary.pdf)**　[Source notes](SOURCES.md)　[Reproduce the estimates](replication/README.md)

![Four doubling bands of losses. At tail exponent two they contribute equally to squared loss. At exponent three the contributions halve: one, one-half, one-quarter, one-eighth.](figures/loss-bands.svg)

If the next band of losses is twice as severe but only four times rarer, it contributes just as much to variance as the band before it. A trader can spend a career without seeing that next band. **Could institutions that size trades by variance drive markets toward this boundary?**

## An exact result, an open question

A classical volatility model produces an inverse-square return tail when one unit of its variance state carries forward on average. The result is exact. The economic question is whether competition makes that restriction hold in real markets. A desk using its full allowance is not the same thing as an entire market passing risk forward one for one.

The paper also gives a counterexample: a market can have tail index two and **finite** variance. That is why observing the number alone cannot identify either the mechanism or the risk.

## What the U.S. history shows

![Expanding estimates of the downside tail exponent through December 11, 2026. The 1928-start series ends at 3.09; the 1962-start series ends at 2.91.](figures/history.png)

With a **1962 start**, crashes in 1987 and 2008 produce two conspicuous drops. With a **1928 start**, the same drops are smaller. At the primary cutoff, the estimates end at **2.91 and 3.09**, respectively; at the 1% and 2% cutoffs, their ordering reverses. This is a comparison of downside daily log returns and overlapping histories—not a proof of convergence. Pre-1957 price observations are from a predecessor index.

## Explore the work

| If you want to… | Start here |
| :-- | :-- |
| Follow the argument from the four loss bands to a testable hypothesis | [Eight-page paper](paper/variance-boundary.pdf) · [LaTeX](paper/variance-boundary.tex) |
| Check what comes from prior research | [Annotated source ledger](SOURCES.md) · [Bibliography](paper/references.tex) |
| Inspect the historical record | [Annual estimates](data/expanding_comparable.csv) · [Threshold sensitivity](data/sample_dependence.csv) · [Data provenance](data/PROVENANCE.md) |
| Recompute from your own data | [Replication guide](replication/README.md) · [Estimator](replication/hill.py) |

### Check the release locally

~~~sh
python3 -B replication/test_hill.py
python3 -B replication/validate.py
~~~

These commands test the estimator and validate the frozen tables; they do **not** reconstruct the historical returns. Raw vendor data is not redistributed. For a full rebuild, follow the [input and calendar instructions](replication/README.md). To typeset the paper, run `tectonic variance-boundary.tex` from `paper/`; font selection can affect pagination.
