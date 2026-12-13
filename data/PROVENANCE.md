# Empirical data provenance — 2026-12-13 vintage

Only **derived statistics** are distributed here. [Expanding estimates](expanding_comparable.csv) and [sample sensitivities](sample_dependence.csv) are described in the [replication guide](../replication/README.md). That guide separates validation with no inputs from a full rebuild using data obtained by the reader.

## Index price series

Source: [Yahoo Finance, S&P 500 historical data, symbol ^GSPC](https://finance.yahoo.com/quote/%5EGSPC/history/); the JSON extracts use its [daily chart endpoint](https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1=-1328140800&period2=-628473600&interval=1d). Use **Close**, not an adjusted price or a total-return index. The first observed close, 1927-12-30, is a base price; the first return is dated 1928-01-03. The terminal close and return are 2026-12-11. The [S&P 500 index](https://www.spglobal.com/spdji/en/indices/equity/sp-500/) launched on 1957-03-04. Earlier observations represent the vendor's predecessor history, including the daily 90-stock composite, not a live 500-stock portfolio. No claim is made that present-day index rules or trading calendars held throughout.

Five retained extracts were combined in the order shown. JSON daily timestamps were interpreted as UTC calendar dates and paired with reported non-null close quotes; the CSV supplied its date labels directly. For each extracted trading date preserve the full reported numeric precision. Require agreement on common dates, merge by date and order the final union chronologically; do not concatenate returns. Later extracts take precedence on overlaps, but every overlapping close was numerically identical here. Hashes below fingerprint the **specific retained extract bytes**, not a guarantee that a new provider response or a rewritten CSV will have the same hash.

| Format | Capture date (UTC) | Non-null close coverage, inclusive | Rows | Common dates with prior union | SHA-256 |
|---|---|---|---:|---:|---|
| Daily chart JSON | 2026-12-13 | 1927-12-30–1950-01-31 | 5,517 | — | `2db4aae4b4300ea14f602ff9afa9f4e20a0f8af036ea5847a86d03a0e7df7251` |
| Daily chart JSON | 2026-11-26 | 1950-01-06–1989-12-29 | 10,051 | 18 | `6a4c91d1b6de012de4281166cfb6743298c4a5a0af5dc319c49108f0aa6b50f0` |
| Yahoo via yfinance, CSV | 2026-09-21 | 1956-12-28–2025-12-31 | 17,369 | 8,302 | `cdfc45d47537a9d6d9090ddaf0663a9d0ca3b888210c11329b0bbf997d879894` |
| Daily chart JSON | 2026-11-26 | 1989-11-29–2026-11-25 | 9,316 | 9,089 | `7b8b6bd7abf581151f3da463a5e46b13bfeee54583dccd235dad27b8f5d03c15` |
| Daily chart JSON | 2026-12-13 | 2026-11-23–2026-12-11 | 14 | 3 | `ea3a6cc601b0b4598e286d42542d687cafc38354b962307cdbf9c1799e826e5a` |

The union comprises **24,855 closes and 24,854 observed-close returns**. The two closes around the longest gap are 1933-03-03 and 1933-03-15 (12 calendar days). The index series has **no Saturday observations** from 1928 through the last prelaunch return, 1957-03-01; the French series has **1,084** in that interval. Consequently some early close-to-close intervals can span multiple trading sessions. No missing-day zero, estimated Saturday close or synthetic reopening price is introduced. The historical date fingerprint verifies the series as observed, **not** the historical completeness of exchange coverage.

## French broad-market comparison

Source: Kenneth R. French Data Library, [U.S. daily Fama/French research factors CSV ZIP](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip); [market definition](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html). The archive was retrieved on 2026-12-13. Its extracted CSV header identifies the **202610 CRSP database**; SHA-256 of the retained extracted CSV text bytes (not the ZIP) is `f163a4c7445a82739131913ef6ce4e214f314bf4f8ccd9cdf34deddfc896dab1`. The downloadable file is mutable. Monthly refreshes and historical revisions can change results even when a reader truncates a newer file at the same date.

The market is a CRSP value-weighted portfolio of eligible U.S. common stocks, not the S&P index. Add the daily risk-free field RF back to Mkt−RF; both are reported in **percent**, rounded by the source. Convert the dividend-inclusive simple market return to a log return via log1p[(Mkt−RF + RF)/100]. Do not use the excess return alone, difference the factor rows, or splice this series into the index. Coverage: **26,360 return dates**, 1926-07-01 through 2026-10-30; the first row already describes a return. The bank-holiday-era 12-day date gap appears here as well; each French observation retains the provider's original return, with no reconstruction of intervening days. From 1962-01-02 through 2026-10-30 the two observed date sets match (16,317 dates), but their returns differ. Matching end dates is a construction check, not independent evidence about another market's history.

## Date fingerprints and limits

For each retained input, hash the UTF-8/ASCII ISO date followed by a single LF byte for every row in ascending order, including the final newline. These hashes record only the **sequence of dates** within the fixed sample; they are invariant to CSV header spelling, line endings and price serialization. The rebuild checks them independently of output-value comparisons.

| Input | Date-vector SHA-256 |
|---|---|
| Index, including base close | `c92d6c61e69e33985e2ae088ad6301ccde65e45b974f4b2883971a624d0c24ec` |
| French daily factor rows | `f4fae95a966e3a6072abae988985edddf6761cd2c8439a20c7860175b1fd44e2` |

## Rights and availability

No raw prices, individual vendor returns, French factor rows, vendor archives, or provider credentials are included. The French source carries a copyright notice for Eugene F. Fama and Kenneth R. French; market and index data may also be subject to vendor, exchange, CRSP and index-provider terms. Access to a public web page or library is not a grant of redistribution rights. Obtain any inputs independently under terms applicable to your intended use. No repository license grants rights in those third-party inputs, names or marks. The public scripts are offline and do not bypass access controls or offer to download data. If the exact vintage is unavailable, the derived tables and synthetic tests remain verifiable, but an exact raw-input replication cannot be promised.
