import streamlit as st
from pathlib import Path

IMG = Path(__file__).parent.parent.parent / "images"

st.set_page_config(page_title="Purchase Prediction", layout="wide")
st.title("Purchase Prediction")
st.markdown("The funnel and channel analyses describe what happened in aggregate. This page goes one level deeper: using session-level features to predict whether an individual session will result in a purchase, and to quantify which factors matter most. Three models were trained and compared (Logistic Regression, Random Forest, and Gradient Boosting), with results feeding directly back into the channel and audience targeting recommendations.")

st.info("**Leakage fix & feature selection applied:** the original `pageviews`/`time_on_site` features were GA's full-session totals, which include checkout and order-confirmation hits that only exist because the session already ended in a purchase. The numbers on this page use leakage-safe features (behavior before the session enters checkout only), plus a genuinely pre-decision `distinct_products_viewed` feature. A candidate `add_to_cart_events` feature was tested and excluded - not because it leaked, but because it was a near-tautology that mostly restated a funnel stage. See notebook `06_purchase_prediction.ipynb`, Sections 2 and 9, for the full before/after analysis and the evidence behind each feature decision.")

st.markdown("---")

st.subheader("Model Comparison (ROC Curves)")
col1, col2 = st.columns([2, 1])
with col1:
    st.image(str(IMG / "roc_comparison.png"), use_container_width=True)
with col2:
    st.markdown("**AUC-ROC / PR-AUC Results**")
    st.markdown("""
| Model | AUC-ROC | PR-AUC |
|---|---|---|
| Logistic Regression | 0.951 | 0.192 |
| Random Forest | 0.963 | 0.236 |
| Gradient Boosting | 0.965 | 0.259 |
""")

st.markdown("""
- The original (leaky) version of this model scored AUC 0.982-0.986 and PR-AUC 0.34-0.43; removing the checkout-page inflation dropped PR-AUC ~40% in relative terms even though AUC only dropped 0.02-0.03 - confirming the original models leaned heavily on leaked information
- PR-AUC, not AUC-ROC, is the metric to trust at this 1.30% base rate: AUC-ROC can look strong even when absolute precision is weak, since it's measured against the huge negative class; PR-AUC's own baseline is the conversion rate itself
- The signal that remains is real: PR-AUC of 0.19-0.26 represents roughly a 15-20x lift over the 1.30% base rate, built entirely from information available before checkout
- Low precision is a base rate problem, not a model problem: at 1.30% conversion rate, even a well-calibrated model flags many non-buyers; use the raw probability score for ranking sessions rather than a binary prediction
""")

st.markdown("---")

st.subheader("Feature Importance (Leakage-Safe)")
st.image(str(IMG / "feature_importance.png"), use_container_width=True)

st.markdown("""
- `pageviews` is still the top predictor even without the leak, but less dominant than before the fix: Random Forest importance 0.37, Gradient Boosting 0.76 - genuine pre-checkout browsing depth, not checkout-page count
- `distinct_products_viewed` adds modest, genuine signal: 2nd-ranked in Random Forest (0.21 importance), present but secondary in Gradient Boosting; slightly negative in Logistic Regression (likely a mild suppressor effect once `pageviews` is already in the model)
- `time_on_site` is close to zero as a linear predictor - most of its original signal was time spent in the payment flow, which doesn't exist before a purchase decision
- `ch_Referral` coefficient is near zero after controlling for `is_returning`: Referral's 6.25% raw conversion rate is returning visitor behavior, not a channel effect
- `ch_Affiliates` is the strongest negative predictor: worst channel even after controlling for all session characteristics, consistent with the budget optimization recommendation to cut it
""")

st.markdown("---")

st.subheader("Recommendations")
st.markdown("""
- **Use probability scores, not binary predictions:** rank sessions by predicted purchase probability to prioritize high-intent users for retargeting or personalization; a binary threshold at 1.30% base rate will produce too many false positives to be actionable
- **Prioritize US returning visitors with high pre-checkout browsing depth and breadth:** these features dominate all models; targeting sessions that are US-based, returning, and show high pageview counts and product views before any checkout activity will capture the highest-probability buyers
- **Do not attribute Referral's conversion rate to the channel:** after controlling for returning visitor status, the channel effect disappears; Referral works because it brings back returning visitors, not because the referral touchpoint itself converts
- **Affiliates cuts are model-confirmed:** the negative coefficient holds across all three model types, before and after the leakage fix, after controlling for all other session features; this is not a volume problem but a quality problem
""")
