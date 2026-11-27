# End-to-End E-commerce Analytics and Revenue Modeling

An end-to-end data analysis project using the Google Analytics Sample Ecommerce Dataset on BigQuery. The goal is to understand user behavior across the purchase funnel, evaluate channel performance, and produce data-driven recommendations for budget allocation and conversion improvement.

**Dashboard:** [https://ecommerce-analytics-ml.streamlit.app/](https://ecommerce-analytics-ml.streamlit.app/)

---

## Dataset Overview

**Source:** [Google Analytics Sample Dataset](https://console.cloud.google.com/marketplace/product/obfuscated-ga360-data/obfuscated-ga360-data) (BigQuery public data)

**Tables used:**
- `ga_sessions_*`: one table per day, sharded by date (Aug 2016 to Aug 2017, 366 days total)
- `daily_total_visits`: confirmed to match `ga_sessions_*` row counts per day

**Schema highlights:**
- Each row is one session. Nested fields (`hits`, `customDimensions`) require `UNNEST` in SQL.
- Monetary values (`totalTransactionRevenue`, `productPrice`) are stored in micros. Divide by 1,000,000 to get USD.
- `totals.bounces`, `totals.transactions`, and `totals.timeOnSite` use structural NULLs (NULL has meaning, not missing data).
- `campaign` and `city` use `"(not set)"` as a placeholder instead of NULL.
- Pure web dataset: all sessions are pageview-based, screenviews are NULL throughout.

---

## Dataset Statistics

Aggregated across all 366 daily tables (Aug 2016 to Aug 2017):

| Metric | Value |
|---|---|
| Total sessions | 903,653 |
| Unique visitors | 714,167 |
| Avg time on site | 4.4 min |
| Avg hits per session | 4.6 |
| Avg pageviews per session | 3.8 |
| Total transactions | 12,115 |
| Total revenue | $1,780,149 |
| Conversion rate | 1.34% |

**Key distribution findings:**
- Sessions peak in Nov/Dec 2016 (holiday season), with a sharp post-holiday drop in Jan 2017.
- Transaction revenue is heavily right-skewed: median $55.61 vs mean $154.59. A small number of large purchases pull the average up.
- Over 50% of sessions have just 1 pageview. The 90th percentile is 9 pages, reflecting a large low-engagement population alongside a smaller group of highly engaged users.

---

## Project Structure

```
ads-campaign-optimization/
├── notebooks/
│   ├── 01_data_overview.ipynb      # schema, distributions, data quality
│   ├── 02_eda.ipynb                # traffic, device, geography, purchase behavior, campaign analysis
│   ├── 03_funnel_analysis.ipynb    # purchase funnel drop-off by device, channel, country, visitor type, and time
│   ├── 04_product_analysis.ipynb   # product revenue, conversion rates, brand comparison, revenue per visit
│   ├── 05_budget_optimization.ipynb # channel efficiency, diminishing returns model, session allocation optimization
│   ├── 06_purchase_prediction.ipynb # logistic regression, random forest, and gradient boosting to predict session-level conversion
│   └── 07_experiment_design.ipynb  # A/B test design for mobile navigation redesign, with sample size calculation and decision rules
├── images/                          # saved chart outputs
├── sql/
│   ├── funnel_analysis.sql          # all BigQuery queries from 03_funnel_analysis.ipynb
│   └── product_analysis.sql         # all BigQuery queries from 04_product_analysis.ipynb
├── data/                            # intermediate CSV outputs
│   ├── product_category_map.csv        # canonical product-to-category mapping
│   ├── product_category_normalized.csv # normalized categories and brand tags
│   └── source_medium_breakdown.csv     # session and revenue breakdown by source/medium
├── credentials/                     # gitignored, BigQuery service account key
├── reports/
│   └── project_charter.md           # objectives, scope, and success metrics
└── dashboard/
    ├── app.py                       # navigation entry point
    └── pages/
        ├── 0_Project_Overview.py    # summary, objectives, key findings, recommendations
        ├── 1_EDA.py                 # pageview depth, purchase behavior, browser/device, geography
        ├── 2_Traffic_and_Channel.py # channel performance, monthly trends, campaign analysis
        ├── 3_Funnel_Analysis.py     # funnel drop-off by device, channel, country, visitor type, time
        ├── 4_Product_Analysis.py    # revenue by category, view-to-cart, revenue per view, brand comparison
        ├── 5_Budget_Optimization.py # diminishing returns model, scenario analysis, channel efficiency
        ├── 6_Purchase_Prediction.py # ROC curves, feature importance, model results
        └── 7_Experiment_Design.py   # experiment design, sample size, decision rules, post-launch guidance
```

---

## Traffic & Channel Insights

- **US concentration**: the US generates 94% of transactions from 40% of sessions. Canada is the only other market with meaningful traction. All other countries convert below 0.16%.
- **Referral is the highest-quality channel**: ~6.25% conversion rate and $718K revenue despite ranking 4th in sessions (after excluding `analytics.google.com`, a non-converting internal traffic source). Social drives reach but almost no revenue.
- **Engagement predicts purchase**: purchasers view a median of 37 pages vs 2 for non-purchasers. Below ~10 pageviews, almost no one buys.
- **Holiday traffic does not equal holiday revenue**: November had the most sessions but the lowest conversion rate. December had the highest conversion but one of the lowest AOVs; holiday buyers are decisive but spend less per order.
- **Campaign tracking is sparse**: only 3 of 8 named campaigns generated transactions, totalling less than 2% of total revenue. AW - Accessories and AW - Dynamic Search Ads are the only campaigns with measurable return.
- **AOV needs context**: Display, Japan, and April 2017 all appeared to be high-value segments, but each was driven by a small number of extreme orders rather than consistent performance.
- **Mobile barely converts**: Chrome at 1.76% vs Safari at 0.43%. Mobile browsers convert below 0.2%.

---

## Funnel Insights

- **86% of sessions never see a product page.** The biggest loss in the funnel is at discovery, not checkout. Only 1.30% of all sessions result in a purchase.
- **Checkout friction is at Payment and Review, not the confirm button.** Significant drop-off occurs entering payment details and at the review screen; almost no one abandons after reaching the final confirm step.
- **Mobile converts at 4x lower rate than desktop.** Drop-off starts from the first funnel step: mobile users are less likely to reach a product page, add to cart, and complete checkout at every stage. The gap between mobile and desktop widens further at Add to Cart.
- **Referral converts best because it enters the funnel deeper and drops off less.** Social drives high volume but 98% of sessions never click into a product.
- **International traffic faces a checkout wall.** US converts at 28x the rate of Rest of World. International users who do reach checkout drop off at 89% before completing, suggesting shipping restrictions or unsupported payment methods.
- **Returning visitors are 22% of sessions but 61% of purchases.** They convert at 6x the rate of new visitors, and their drop-off rate declines at every funnel step.
- **Best time to convert: Monday and Friday, 10 AM - 2 PM Pacific.** Weekday intent is nearly double weekend rates.

---

## Product Insights

- **Revenue is concentrated but not extreme:** the top 20% of products account for 69.4% of revenue; the bottom 50% contribute only 7.5%. A manageable set of ~50 products drives half of all revenue.
- **Apparel dominates revenue, Office dominates volume:** Apparel accounts for 39.3% of total revenue. Office leads in units sold at a low effective price, driven by bulk journal and notebook orders that signal corporate gifting.
- **Bags and Electronics have a view-to-cart problem (~18%):** both categories draw high traffic but rarely convert to add-to-cart. Accessories convert best into the cart (41%) but worst out of it (22%) - impulse adds that get abandoned if the session does not result in a primary purchase.
- **Google brand has a consistent purchase conversion advantage:** in matched-pair comparisons (same product, different brand), Google cart-to-purchase exceeds YouTube in all 4 pairs and Android in 3 of 4. Google converts at 2x YouTube's rate on journals even when priced higher, indicating strong brand-driven pricing power.
- **Two drivers of high revenue per detail-view session:** high unit price (premium items generate meaningful revenue even with modest purchase rates) and bulk buying (cheap items bought in large quantities per session, likely corporate gifting). The highest-traffic high-yield products are the most efficient targets for incremental traffic investment.

---

## Channel Optimization Insights

- **Social and Affiliates are confirmed candidates for reallocation:** Social drives 226K sessions but only $8K revenue (0.06% conversion); Affiliates yields $654 over the full year. Both hit the optimizer's 30% floor in every scenario — the most robust finding in the model.
- **Referral is the highest-efficiency controllable channel:** log revenue coefficient ~13x Paid Search. Most of its $718K revenue is last-non-direct-click attributed — users acquired via referral touchpoints who returned and purchased later. Growing Referral means more acquisition touchpoints, not same-session conversions.
- **Recommended starting point is S3 (Moderate rebalance):** halve Social and Affiliates, double Referral, grow Paid Search and Display 50%. Projects +$51K revenue vs baseline.
- **Dollar optimization is not possible with this dataset:** no ad spend data means the model optimizes session counts as a proxy for budget. The critical unknown is cost-per-session by channel — particularly whether Paid Search CPC is lower than revenue per Paid Search session. Without this, scenarios are directional only.

---

## Purchase Prediction Insights

**Note on target leakage and feature selection (see notebook 06, Sections 2 & 9):** an earlier version of this model used GA's full-session totals (`pageviews`, `time_on_site`) directly, which leaked the purchase outcome into the features — those totals include checkout/confirmation hits that only exist because the session already converted. The numbers below are from the corrected pipeline: `pageviews`/`time_on_site` computed only from hits *before* checkout, plus a genuinely pre-decision `distinct_products_viewed` feature. A candidate `add_to_cart_events` feature was tested and excluded — not because it leaked, but because it was a near-tautology (94% of sessions never add to cart and convert at just 0.18%; the feature alone nearly matched the full model's score without revealing new information).

| Model | AUC-ROC | PR-AUC |
|---|---|---|
| Logistic Regression | 0.951 | 0.192 |
| Random Forest | 0.963 | 0.236 |
| Gradient Boosting | 0.965 | 0.259 |

- **PR-AUC, not AUC-ROC, is the metric to trust at this 1.30% base rate**: AUC-ROC can look strong (0.95+) even when absolute precision is weak, since it's measured against the huge negative class; PR-AUC's own baseline is the conversion rate itself, so it reflects what actually matters — of the sessions flagged as likely buyers, how many really are.
- **Leakage was real and substantial**: the original (leaky) version of this model scored AUC 0.982-0.986 and PR-AUC 0.34-0.43. Removing just the checkout-page inflation (before adding any new feature) dropped PR-AUC ~40% in relative terms even though AUC only dropped 0.02-0.03 — confirming the original models were leaning heavily on leaked information.
- **`pageviews` is still the top predictor even without the leak**: RF importance 0.37, GB importance 0.76 — genuine pre-checkout browsing depth is real signal, just less dominant than when it included checkout pages.
- **`distinct_products_viewed` adds modest, genuine signal**: 2nd-ranked in Random Forest (0.21 importance), present but secondary in Gradient Boosting; slightly negative in Logistic Regression (likely a mild suppressor effect once `pageviews` is already in the model).
- **`ch_Referral` coefficient is near zero after controlling for `is_returning`**: validates the notebook 05 attribution finding — Referral's 6.25% raw conversion rate is returning visitor behavior, not a channel effect.
- **`ch_Affiliates` is the strongest negative predictor**: worst channel even after controlling for all session characteristics; consistent with the budget optimization recommendation to cut it.
- **Low precision is a base rate problem, not a model problem**: with 1.30% conversion rate, even a well-calibrated model flags many non-buyers. Use the raw probability score for ranking sessions rather than a binary prediction.

---

## Experiment Design Insights

- **Target: mobile session to product page, not checkout.** The 86% first-step drop-off is the biggest funnel loss; mobile is worse at 12.38% product page view rate vs 14.45% on desktop.
- **Intervention: mobile homepage navigation redesign** — simpler menu structure, more prominent category entry points. Tablet excluded (smallest segment, screen size closer to desktop).
- **Primary metric: mobile product page view rate.** Directly measures whether the change moves users into the funnel. Guardrail metrics are desktop conversion rate and desktop revenue per session, which should be unchanged by a mobile-only intervention.
- **At 20% MDE, only 2,372 sessions per group are needed** (4,744 total). At 570 avg daily mobile sessions, raw duration is 8.3 days, rounded up to 2 weeks to cover a full weekday/weekend cycle.
- **Secondary metric is revenue per session, not add-to-cart or conversion rate.** Downstream UX is unchanged by the navigation intervention; add-to-cart and conversion rates for users who already reach a product page should not be expected to move.

---

## Recommendations

- **Run the mobile navigation A/B test:** 86% of sessions never reach a product page; mobile converts at 4x lower than desktop starting from the first funnel step. The experiment is fully designed with 2,372 sessions per group and a 2-week recommended duration.
- **Reallocate Social and Affiliates to Referral acquisition touchpoints:** Social at 0.06% conversion and Affiliates at $654 annual revenue cannot justify meaningful spend. Referral is the highest-efficiency channel (~13x Paid Search revenue coefficient); growing it means more partnerships and content placements, not simply increasing spend.
- **Prioritize returning visitor retention:** returning visitors are 22% of sessions but 61% of purchases at 6x the conversion rate. Email, retargeting, and loyalty programs targeting returning users have a higher expected return than broad new-user acquisition.
- **Direct incremental traffic to the top ~50 products:** these drive half of all revenue. Paid or referral traffic pointed at high-yield product pages is more efficient than broad category campaigns. Investigate Bags and Electronics product pages specifically (high traffic, ~18% view-to-cart).
- **Leverage Google brand pricing power:** Google-branded products convert at 2x YouTube equivalents even at higher price points. Expanding the Google-branded assortment or increasing its navigation visibility has a data-supported return.
- **Use purchase prediction scores for session targeting:** leakage-safe models reach AUC 0.95-0.965 (PR-AUC 0.19-0.26) using only pre-checkout behavior. Rank sessions by probability score to prioritize US returning visitors with high pre-checkout browsing depth and breadth; avoid binary predictions at a 1.30% base rate.
- **Address checkout Payment and Review friction as a follow-on:** once the top-of-funnel mobile gap is closed, these two checkout steps have the highest remaining drop-off and become the next highest-leverage opportunity.

---

## Phases

- [x] Phase 1: Project Charter (`reports/project_charter.md`)
- [x] Phase 2: Data Overview (`01_data_overview.ipynb`)
- [x] Phase 3: EDA (`02_eda.ipynb`)
- [x] Phase 4: Funnel Analysis (`03_funnel_analysis.ipynb`)
- [x] Phase 5: Product Analysis (`04_product_analysis.ipynb`)
- [x] Phase 6: Channel & Budget Optimization (`05_budget_optimization.ipynb`)
- [x] Phase 7: Purchase Prediction (`06_purchase_prediction.ipynb`)
- [x] Phase 8: Experiment Design (`07_experiment_design.ipynb`)
- [x] Phase 9: Static Dashboard (`dashboard/`) — [https://ecommerce-analytics-ml.streamlit.app/](https://ecommerce-analytics-ml.streamlit.app/)
