# Website Funnel, Lead Quality & Quote-to-Close Analyzer

An end-to-end exploratory and inferential data analytics project evaluating how service inquiries convert from initial contact and quote requests into paid bookings across acquisition channels and response-time windows.

> **Data Note:** This project uses a simulated 72-record sample dataset (`inquiries.csv`) modeled on realistic service-business lead and quote workflows for portfolio and statistical demonstration purposes.

## Business & Statistical Questions
1. Does booking conversion differ significantly across acquisition channels (`Calculator Quote`, `Referral`, `Google Search`, `Website Form`, `Instagram DM`)?
2. Do booked inquiries experience significantly shorter first-response times than non-booked inquiries?
3. Which channels generate the strongest realized revenue relative to quoted pipeline value?

## Methodology & Statistical Tests
* **Data Validation & Segmentation:** Standardized timestamps, booking indicators (`Booked` vs. non-booked), and first-response time buckets (`<= 1 hr`, `1-6 hrs`, `6-24 hrs`, `> 24 hrs`).
* **Chi-Square ($\chi^2$) Test of Independence:** Evaluated statistical association between `source_channel` and booking status, accompanied by Cramér's V effect size and minimum expected cell count checks.
* **Mann-Whitney U Test:** Compared `first_response_hours` distributions between booked and non-booked leads (chosen over a parametric t-test due to right-skewed response times and outliers), accompanied by rank-biserial correlation.

## Visual Outputs (`charts/`)
* `01_conversion_by_channel.png` — Booking conversion rate and counts across source channels.
* `02_revenue_by_channel.png` — Quoted pipeline value vs. realized revenue by source channel.
* `03_conversion_by_response_time.png` — Booking conversion rate across first-response time windows.
* `04_response_time_boxplot.png` — Distribution of response times for booked vs. non-booked leads.

## Key Takeaways
* **Lead intent & structure matter:** Interactive quote/calculator flows and referrals capture higher-intent leads that convert more reliably than casual social DMs.
* **Speed to lead impacts close rates:** Fast initial follow-up strongly aligns with higher booking conversion, while delayed responses correlate with lost/unconverted inquiries.
* **Actionable next step for businesses:** Pair clear quote/booking flows on the website with fast response workflows and source-level revenue tracking.