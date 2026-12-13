# The Variance Boundary

**When can risk management select a tail exponent of two?**

[Read the paper (PDF)](paper/variance-boundary.pdf) · [LaTeX source](paper/variance-boundary.tex) · [Source notes](SOURCES.md) · [Replication guide](replication/README.md)

If a loss twice as large is only four times rarer, moving to the next range of losses does not reduce its contribution to variance. A trading desk can go an entire career without observing that range. Does the fact that desks manage squared risk drive markets toward exactly this boundary?

The paper gives a conditional answer. A classical integrated-GARCH theorem produces the inverse-square tail without assuming that returns follow a power law. But the theorem assumes mean-unit transmission of the variance state. Competition for risk allowances is a possible explanation for the restriction, not a proof. The paper develops that distinction, gives a counterexample in which an exponent of two coexists with **finite** variance, and specifies a mandate-based empirical test.

![Two histories of the downside Hill exponent, through December 11, 2026. The 1928 start ends at 3.09 and the 1962 start at 2.91.](figures/history.png)

**Read the evidence:** At the same square-root cutoff the longer U.S. price-index history does not continue the shorter sample’s apparent staircase toward two. Other tail cutoffs reverse the direction of the start-date effect. These estimates describe downside daily log returns, not loss probabilities on an unlevered simple return and not the exponent of a density.

## Reproduce and inspect

- [Expanding histories](data/expanding_comparable.csv) and [threshold sensitivity](data/sample_dependence.csv) are derived results, not vendor price data.
- See the [replication guide](replication/README.md) for input requirements and checks. Historical raw prices are not redistributed. A publication-time snapshot is distinct from a later vendor revision.
- To typeset: from `paper/`, run `tectonic variance-boundary.tex`. Font fallback is supported; layout may differ by platform. No claim of byte-identical PDF builds is made.

Working paper, December 2026. The technical result belongs to the cited literature; the proposed institutional interpretation and empirical design are hypotheses. No trading recommendation or claim of peer review.
