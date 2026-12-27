import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")

RED, TEAL = "#EF4444", "#14B8A6"

st.markdown("""
<style>
.stApp {background:#f6f8fb}
[data-testid="stMetric"] {background:white;padding:16px;border:1px solid #e6eaf0;border-radius:12px}
.insight {background:white;border-left:4px solid #14B8A6;padding:14px 18px;border-radius:8px}
</style>
""", unsafe_allow_html=True)

city = pd.DataFrame([
    {"City":"Bengaluru","Night orders":10070,"Night contribution":-56452.858,"Contribution / order":-5.6060,"Net GMV":32123771.74},
    {"City":"Gurugram","Night orders":5239,"Night contribution":-289421.902,"Contribution / order":-55.2437,"Net GMV":17017372.66},
    {"City":"Hyderabad","Night orders":5061,"Night contribution":-285900.4164,"Contribution / order":-56.4909,"Net GMV":16815852.52},
    {"City":"Mumbai","Night orders":8973,"Night contribution":-119917.8748,"Contribution / order":-13.3643,"Net GMV":29164027.49},
])
period = pd.DataFrame([
    {"Period":"Night","Delivered orders":29343,"Delivered revenue":3336581.5704,"Rider cost":1701894,"Packaging cost":205401,"Refund adjustment":-83379.6216,"Fixed store cost":2097600,"Total contribution":-751693.0512,"Contribution / order":-25.617457},
    {"Period":"Day","Delivered orders":144383,"Delivered revenue":20067264.7592,"Rider cost":5026270,"Packaging cost":1010681,"Refund adjustment":-330832.205,"Fixed store cost":0,"Total contribution":13699481.5542,"Contribution / order":94.882926},
])
experiment = pd.DataFrame([
    {"Group":"Control","Assigned users":20902,"Users with night orders":4426,"Night orders":13589,"Avg night orders / assigned user":0.6501291742},
    {"Group":"Free Delivery","Assigned users":21098,"Users with night orders":4542,"Night orders":15754,"Avg night orders / assigned user":0.7467058489},
])
answers = pd.DataFrame([
    ["Q1","Delivered orders after cleaning","316,981 orders"],
    ["Q2","Highest net GMV city since launch","Bengaluru"],
    ["Q3","Night order share since launch","16.89%"],
    ["Q4","Night / Day AOV","₹475.08 / ₹575.30"],
    ["Q5","Night / Day on-time rate","80.31% / 66.58%"],
    ["Q6","Night / Day contribution per delivered order","-₹25.62 / ₹94.88"],
    ["Q7","Worst night contribution city","Hyderabad (-₹56.49/order)"],
    ["Q8","Night repeat customer rate","85.72%"],
    ["Q9","Night / Day refund rate","2.72% / 1.81%"],
    ["Q10","Duplicate order rows removed","3,702"],
    ["Q11","Raw UTC-stamped timestamp rows","102,224"],
    ["Q12","Free Delivery experiment lift","+14.85%"],
], columns=["Question","Business question","Result"])

st.title("🌙 Zippto Night Owl")
st.caption("Night-time profitability analysis & Free Delivery experiment evaluation · Four-city operating review")

with st.sidebar:
    st.header("Dashboard controls")
    selected_city = st.selectbox("City focus", ["All cities"] + city["City"].tolist())
    st.caption("Night window: 00:00 inclusive to 04:00 exclusive IST")
    st.divider()
    st.markdown("[GitHub project repository](https://github.com/Meghanareddy917/zippto-night-owl)")
    st.markdown("[Final business analysis report](https://docs.google.com/document/d/1-5hF-FNdCxDsdMbVpzVK7hcJsZQaj3zXu4TBSX8Obfo/edit?usp=sharing)")
    st.markdown("[CFO recommendation memo](https://docs.google.com/document/d/1h9l3mGqB5zpguIpsY5h5W1BLXbAkOEepvuWRKIEC4E4/edit?usp=sharing)")

st.subheader("Executive snapshot")
c1,c2,c3,c4 = st.columns(4)
c1.metric("Night order share", "16.89%")
c2.metric("Night contribution / order", "−₹25.62", delta="Loss-making", delta_color="inverse")
c3.metric("Day contribution / order", "₹94.88")
c4.metric("Free Delivery lift", "+14.85%", delta="Statistically significant")
st.markdown('<div class="insight"><b>Executive takeaway:</b> Night-time demand is meaningful and repeat behaviour is strong, but night operations lose ₹25.62 per delivered order. Improve unit economics before scaling; Hyderabad and Gurugram need the most urgent attention.</div>', unsafe_allow_html=True)

t1,t2,t3,t4,t5 = st.tabs(["Overview","City economics","Day vs Night","Free Delivery experiment","12 business questions"])
with t1:
    a,b = st.columns([1.2,1])
    with a:
        st.subheader("Contribution per delivered order")
        fig = px.bar(period, x="Period", y="Contribution / order", color="Period",
                     color_discrete_map={"Night":RED,"Day":TEAL}, text_auto=".2f")
        fig.add_hline(y=0, line_dash="dash")
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white", yaxis_title="₹ / order")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        st.subheader("Demand & customer health")
        st.metric("Delivered orders (cleaned)", "316,981")
        st.metric("Night repeat customer rate", "85.72%")
        st.metric("Night on-time delivery", "80.31%")
        st.metric("Night refund rate", "2.72%")
with t2:
    st.subheader("City-level night unit economics")
    view = city if selected_city == "All cities" else city[city.City == selected_city]
    a,b = st.columns(2)
    with a:
        fig = px.bar(view.sort_values("Contribution / order"), x="City", y="Contribution / order",
                     color="Contribution / order", color_continuous_scale=["#EF4444","#F59E0B","#14B8A6"],
                     text_auto=".2f", title="Contribution per night order")
        fig.add_hline(y=0, line_dash="dash")
        fig.update_layout(coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white", yaxis_title="₹ / order")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        fig = px.bar(view.sort_values("Net GMV", ascending=False), x="City", y="Net GMV",
                     color="City", text_auto=",.2s", title="Net GMV since launch")
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white", yaxis_title="₹")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(view.style.format({"Night orders":"{:,.0f}","Night contribution":"₹{:,.0f}","Contribution / order":"₹{:.2f}","Net GMV":"₹{:,.0f}"}), use_container_width=True, hide_index=True)
    st.info("Hyderabad (−₹56.49/order) and Gurugram (−₹55.24/order) are the weakest night markets. Bengaluru is closest to break-even (−₹5.61/order).")
with t3:
    st.subheader("Day vs Night operating economics")
    metric = st.selectbox("Choose a metric", ["Delivered orders","Delivered revenue","Rider cost","Packaging cost","Refund adjustment","Fixed store cost","Total contribution"])
    fig = px.bar(period, x="Period", y=metric, color="Period", color_discrete_map={"Night":RED,"Day":TEAL}, text_auto=",.3s")
    fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(period.style.format({c:"₹{:,.0f}" for c in period.columns if c not in ["Period","Delivered orders"]} | {"Delivered orders":"{:,.0f}"}), use_container_width=True, hide_index=True)
    st.caption("Night fixed store costs include store-nights with zero orders.")
with t4:
    st.subheader("Free Delivery experiment")
    a,b = st.columns(2)
    a.metric("Control avg night orders / user", "0.6501")
    b.metric("Free Delivery avg night orders / user", "0.7467", delta="+14.85%")
    fig = px.bar(experiment, x="Group", y="Avg night orders / assigned user", color="Group",
                 color_discrete_map={"Control":"#64748B","Free Delivery":TEAL}, text_auto=".4f")
    fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white", yaxis_title="Orders per assigned user")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(experiment, use_container_width=True, hide_index=True)
    st.write("Welch t-test p-value: **1.66 × 10⁻¹⁰** · 95% CI for absolute difference: **0.06696 to 0.12619**.")
    st.warning("Higher order frequency does not prove higher profit. Validate incremental contribution after rider, delivery and promotion costs before scaling.")
with t5:
    st.subheader("Answers to all 12 business questions")
    st.dataframe(answers, use_container_width=True, hide_index=True)
    st.download_button("Download 12-question answer sheet", answers.to_csv(index=False).encode("utf-8"), "zippto_12_business_answers.csv", "text/csv")

st.divider()
st.caption("Aggregated results from the project's verified analysis outputs. No customer-level identifiers are displayed. This is an interactive companion dashboard, not a live operational data feed.")
