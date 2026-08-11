# Kenyan women own phones almost as often as men. They use the internet far less.

**The 2019 census recorded a gender gap in phone ownership of less than one percentage point — and a gap in internet use more than eight times as wide. In nineteen counties, women own more phones than men and still trail them online.**

---

Kenya likes to be described as the Silicon Savannah. The label is not unearned: M-Pesa moves a sum equivalent to a large share of national output every year, and Nairobi's technology sector draws investment from across the continent.

But the country's own census data records something the label obscures. Getting a phone into someone's hands is not the same as getting them online — and the distance between those two things falls much more heavily on women.

## The device is not the barrier

At the 2019 Population and Housing Census, 47.6% of Kenyan men aged three and above owned a mobile phone. For women the figure was 47.0% — a gap of **0.6 percentage points**, which is close to parity by any reasonable standard.

Internet use, recorded in the same census, of the same people, looks nothing like it. 25.1% of men had used the internet, against 20.1% of women: a gap of **5.0 percentage points**, more than eight times the ownership gap.

![Phone ownership is near-equal between the sexes; internet use is not](charts/1_gender_gap.png)

The obvious explanation — that men use the internet more because more men have phones — does not survive contact with the county-level figures.

In **nineteen of Kenya's 47 counties, women own mobile phones at a higher rate than men.** In every one of those nineteen, men still used the internet at a higher rate.

Vihiga is the clearest case. Women there lead men in phone ownership by 4.8 percentage points, the widest female lead in the country. They trail men in internet use by 3.3 points. In Kisumu, phone ownership is level to within a tenth of a point; the internet gap is 6.4 points.

![Counties where women own more phones than men and still use the internet less](charts/2_counties_reversed.png)

Whatever is keeping Kenyan women offline, it is not a shortage of handsets.

## What the census cannot tell us

Here the data stops and inference would begin, so it is worth being exact about the limits.

The census records whether a person owned a phone and whether they had used the internet. It does not record what kind of handset, what it cost to use, who in the household decides how it is used, or what a respondent understood "using the internet" to mean. A feature phone and a smartphone are both a phone. Owning a device and controlling it are not the same thing, particularly within a household.

So the census can establish that the gap is not explained by device ownership. It cannot establish what does explain it. Candidates that other research has raised — the cost of data relative to women's independent income, differences in literacy and schooling, time available after unpaid domestic work, and social norms about what women use phones for — are not testable against this dataset. They would need survey work built for the question.

There is also a vintage problem. This is the most recent Kenyan census, but it was taken in 2019, before the pandemic pushed a great deal of ordinary life online. The pattern reported here should be re-tested against more recent household survey data before anyone treats it as current. What the census does establish is a baseline, and a question worth putting to newer sources.

## Geography compounds it

The gender gap sits on top of a much larger geographic one.

Nationally, 22.6% of Kenyans aged three and above had used the internet. That single number conceals a range from **52.4% in Nairobi City to 6.9% in Turkana** — a spread of more than sevenfold.

Only 11 of 47 counties sit above the national rate. Because the counties below it include most of the country's population, **roughly 64% of Kenyans live in a county where internet use is below the national average** — a reminder that a national mean can describe almost nobody.

![Internet use by county, 2019](charts/3_county_spread.png)

The urban–rural comparison shows the same asymmetry as the gender comparison. Urban phone ownership (62.6%) is 1.6 times the rural rate (40.5%). Urban internet use (42.5%) is 3.1 times the rural rate (13.7%). Again, the ownership gap is modest and the usage gap is large.

Across the 47 counties, phone ownership and internet use correlate strongly (r = 0.87), but the conversion from one to the other varies by a factor of nearly three. In Nairobi, internet use runs at 76% of phone ownership. In Tana River it is 28%. Counties are not simply further along the same road; they are converting the same resource at very different rates.

## Why it matters

Kenya delivers a growing share of public services digitally — from the eCitizen platform to school registration to agricultural payments. Every one of those services is built on the assumption that a citizen who holds a phone can be reached through it.

The census suggests that assumption fails unevenly, and that it fails most often for women — not because they lack the device, but for reasons the device count cannot see. That is a gap that hardware distribution will not close, and that policy aimed at handset access is not designed to find.

---

## Method and reproducibility

All figures are from the **2019 Kenya Population and Housing Census, Volume IV**, published by the Kenya National Bureau of Statistics and obtained via openAFRICA under a Creative Commons Attribution licence. Population figures are from Volume I.

All percentages refer to the population aged three and above, the census's own reporting base.

The census tables interleave county and sub-county rows in a single column, and some names appear at both levels — Kiambu is both a county and a sub-county within it. Matching on name alone double-counts. Rows are instead identified structurally: a row is treated as a county when its total equals the sum of the rows beneath it, up to the next such row. This recovers exactly 47 counties from each table and reconciles to the published national total of 47,564,296.

Code, the download manifest with SHA-256 checksums for every source file, and the cleaned outputs are in this repository. Running `src/01_download.py`, `src/02_analyse.py` and `src/03_charts.py` in order reproduces every number and chart above from the original sources.

*Analysis and charts by Denis Lelaono.*
