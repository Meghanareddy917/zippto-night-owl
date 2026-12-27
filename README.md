# Zippto Night Owl 🌙
### Data Analytics | Profitability Analysis | Experiment Evaluation

## Project Overview
Zippto is a 10-minute grocery delivery platform that launched midnight-to-4 AM delivery across four cities.

This project investigates whether late-night orders generate profits or losses and evaluates the impact of a free-delivery experiment.

## Business Objectives
- Analyse night versus day order performance.
- Evaluate city-level net GMV and profitability.
- Investigate customer repeat behaviour.
- Assess delivery performance and refund rates.
- Measure the impact of free delivery using experiment analysis.
- Provide data-driven recommendations for business decisions.

## Tools and Technologies
- Python
- Pandas
- Data Cleaning and Transformation
- Statistical Analysis
- Power BI
- DAX
- Data Visualization

## Project Structure

- `final_master_analysis.py` — Main Python analysis script.
- `final_answers_all_12_questions.csv` — Answers to the 12 business questions.
- `experiment_group_summary.csv` — Experiment group summary.
- `experiment_lift_result.csv` — Experiment lift results.
- `corrected_city_night_contribution.csv` — City-level night profitability.
- `corrected_night_day_contribution.csv` — Night versus day contribution.
- `q2_city_net_gmv.csv` — City-level net GMV.
- `q8_night_customer_frequency.csv` — Night customer frequency analysis.

## Key Findings

- Total delivered orders after cleaning: 316,981.
- Duplicate order rows removed: 3,702.
- Night order share: 16.89%.
- Night repeat rate: 85.72%.
- Night contribution per order: -₹25.62.
- Day contribution per order: ₹94.88.
- Free-delivery experiment showed a positive night-order frequency lift.

## Experiment Analysis

| Experiment Group | Assigned Users | Average Night Orders per User |
|---|---:|---:|
| Control | 20,902 | 0.650129 |
| Free Delivery | 21,098 | 0.746706 |

The experiment was evaluated using statistical significance testing and a 95% confidence interval.

## Business Recommendation

Investigate night-time operating costs, particularly in weaker-performing cities. Evaluate the long-term economics of free delivery through controlled experiments before scaling.

## Deliverables

- Interactive Power BI dashboard
- Python analysis
- Business analysis report
- CFO recommendation memo

## Author
Bethi Meghana Reddy
