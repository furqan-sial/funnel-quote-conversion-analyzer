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
* **Booking Conversion by Channel:** Conversion rates and inquiry counts across acquisition sources.
  ![Booking Conversion by Channel](charts/01_conversion_by_channel.png)
* **Quoted Pipeline vs. Realized Revenue:** Comparison of quoted amounts and closed revenue by channel.
  ![Quoted Pipeline vs. Realized Revenue](charts/02_revenue_by_channel.png)
* **Conversion by First Response Time:** Booking conversion across follow-up speed buckets.
  ![Conversion by First Response Time](charts/03_conversion_by_response_time.png)
* **Response Delay Distribution:** Spread and outliers of response hours for booked vs. non-booked leads.
  ![Response Delay Distribution](charts/04_response_time_boxplot.png)

## Key Takeaways
* **Lead intent & structure matter:** Interactive quote/calculator flows and referrals capture higher-intent leads that convert more reliably than casual social DMs.
* **Speed to lead impacts close rates:** Fast initial follow-up strongly aligns with higher booking conversion, while delayed responses correlate with lost/unconverted inquiries.
* **Actionable next step for businesses:** Pair clear quote/booking flows on the website with fast response workflows and source-level revenue tracking.

## Limitations & Next Steps
* **Sample Size & Simulation:** Because `inquiries.csv` is a 72-row simulated sample, subgroup counts in specific buckets can be small—so results should be read as an analytical demonstration rather than a live production audit.
* **Future Expansion:** Connect live form/CRM export data, expand the sample size, and test additional predictors such as `service_tier` and `quote_requested` status.
