
# 🌙 Zippto Night Owl
### Night-Time Profitability Analysis & Free Delivery Experiment Evaluation

**Track:** Data Analyst | **Tools:** Python, Pandas, NumPy, SciPy, Power BI, DAX

## 1. Project Overview

Zippto is a 10-minute grocery delivery platform that introduced midnight-to-4 AM delivery across four cities.

This project evaluates whether night-time operations are financially sustainable and measures the impact of a Free Delivery experiment on night-order frequency.

The analysis covers data cleaning, business KPI analysis, unit economics, customer behaviour, experiment evaluation, and business recommendations.

## 2. Business Questions

The analysis addresses 12 business questions:

- Delivered orders after cleaning
- City with the highest net GMV
- Night-time order share
- Night vs. day average order value
- Night vs. day on-time delivery
- Night vs. day contribution profitability
- City with the weakest night contribution
- Night customer repeat rate
- Night vs. day refund rate
- Duplicate records removed
- Raw UTC-stamped timestamps
- Free Delivery experiment lift

## 3. Tools & Technologies

- Python
- Pandas and NumPy
- SciPy statistical testing
- Power BI and DAX
- Data cleaning and transformation
- KPI analysis and visualization
- Experiment analysis and business reporting

## 4. Key Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Duplicate rows removed | 3,702 |
| Night order share | 16.89% |
| Night repeat customer rate | 85.72% |
| Night contribution per order | -₹25.62 |
| Day contribution per order | ₹94.88 |
| Free Delivery experiment lift | +14.85% |

### City-Level Night Profitability

| City | Contribution per Night Order |
|---|---:|
| Hyderabad | -₹56.49 |
| Gurugram | -₹55.24 |
| Mumbai | -₹13.36 |
| Bengaluru | -₹5.61 |

## 5. Experiment Analysis

The Free Delivery experiment compared control and treatment groups using average delivered night orders per assigned user.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Average night orders per user | 0.650129 | 0.746706 |

The treatment group recorded a **14.85% relative lift** in average night orders per assigned user.

Welch's t-test indicated statistical significance (p < 0.001).

However, increased order frequency alone does not establish improved profitability. Incremental contribution and delivery costs should be evaluated before scaling.

## 6. Business Recommendation

**Improve Night Economics Before Scaling.**

- Investigate rider utilization and delivery costs.
- Review night-store operating costs.
- Prioritize Hyderabad and Gurugram for operational improvement.
- Continue controlled Free Delivery experiments.
- Monitor contribution per delivered order as a key profitability guardrail.

## 7. Methodology

- Night period: 00:00 inclusive to 04:00 exclusive, IST.
- Day period: all other hours.
- Test orders excluded.
- Refund records linked to original orders.
- Refund classification based on original order timestamp.
- Experiment outcome: delivered night orders per assigned user, including users with zero orders.
- Contribution calculated using gross margin, discounts, delivery fees, rider costs, packaging costs, refund adjustments, and allocated night-store fixed costs.

## 8. Repository Structure

- `final_master_analysis.py` — Main analysis script.
- `requirements.txt` — Python dependencies.
- `final_answers_all_12_questions.csv` — Business question answers.
- `experiment_group_summary.csv` — Experiment summary.
- `experiment_lift_result.csv` — Experiment lift results.
- `corrected_city_night_contribution.csv` — City-level night contribution.
- `corrected_night_day_contribution.csv` — Night vs. day contribution.
- `q2_city_net_gmv.csv` — City-level net GMV.
- `q8_night_customer_frequency.csv` — Night customer frequency.

## 9. Running the Analysis

Install dependencies:

```bash
pip install -r requirements.txt
```

Place the required source files in the same directory as `final_master_analysis.py`:

- `cleaned_orders_stage1.csv`
- `orders.csv`
- `stores.csv`
- `experiment_assignment.csv`
- `cost_rider_by_hour.csv`
- `cost_sheet.json`

Run:

```bash
python final_master_analysis.py
```

The script generates analysis outputs in the `final_analysis_outputs` folder.

**Note:** The source data files are not currently included in this repository. The script requires access to those files before it can be reproduced from a fresh clone.

## 10. Deliverables

- Python analysis script
- Business question answer sheets
- Experiment analysis outputs
- Power BI dashboard
- Business analysis report
- CFO recommendation memo

## Author

**Bethi Meghana Reddy**

## Power BI Dashboard

## Project Documents

- [Final Business Analysis Report](https://docs.google.com/document/d/1-5hF-FNdCxDsdMbVpzVK7hcJsZQaj3zXu4TBSX8Obfo/edit?usp=sharing)
- [CFO Recommendation Memo](https://docs.google.com/document/d/1h9l3mGqB5zpguIpsY5h5W1BLXbAkOEepvuWRKIEC4E4/edit?usp=sharing)

## Interactive Dashboard

**Live Dashboard:** [Open Zippto Night Owl](https://zippto-night-owl-2jfxezz925vp3kpceeloal.streamlit.app/)

**Power BI File:** [Download PBIX](https://drive.google.com/file/d/15ztCgDgPq8JIhLTjLKM4V9ZA1lhcn5Io/view?usp=sharing)
