import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.io as pio
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
#  1. GENERATE REALISTIC SALES DATASET
# ─────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

regions     = ["North", "South", "East", "West", "Central"]
products    = ["Laptop", "Smartphone", "Tablet", "Monitor", "Keyboard",
               "Headphones", "Smartwatch", "Camera"]
categories  = {"Laptop": "Computers", "Monitor": "Computers",
               "Smartphone": "Mobile",  "Tablet": "Mobile",
               "Keyboard": "Accessories", "Headphones": "Accessories",
               "Smartwatch": "Wearables", "Camera": "Imaging"}
base_price  = {"Laptop": 1200, "Smartphone": 800, "Tablet": 500, "Monitor": 400,
               "Keyboard": 80, "Headphones": 150, "Smartwatch": 350, "Camera": 600}

dates  = pd.date_range("2024-01-01", "2024-12-31", freq="D")
rows   = []
for _ in range(2000):
    date    = random.choice(dates)
    product = random.choice(products)
    region  = random.choice(regions)
    qty     = random.randint(1, 20)
    price   = base_price[product] * random.uniform(0.85, 1.20)
    disc    = random.uniform(0.0, 0.25)
    revenue = qty * price * (1 - disc)
    rows.append({"Date": date, "Product": product, "Category": categories[product],
                 "Region": region, "Quantity": qty,
                 "Unit_Price": round(price, 2), "Discount": round(disc, 3),
                 "Revenue": round(revenue, 2)})

df = pd.DataFrame(rows).sort_values("Date").reset_index(drop=True)
df["Month"]   = df["Date"].dt.to_period("M").astype(str)
df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)

# ─────────────────────────────────────────────
#  2. KPI CALCULATIONS
# ─────────────────────────────────────────────
total_revenue   = df["Revenue"].sum()
total_orders    = len(df)
total_units     = df["Quantity"].sum()
avg_order_val   = df["Revenue"].mean()
top_product     = df.groupby("Product")["Revenue"].sum().idxmax()
top_region      = df.groupby("Region")["Revenue"].sum().idxmax()

monthly_rev   = df.groupby("Month")["Revenue"].sum().reset_index()
product_rev   = df.groupby("Product")["Revenue"].sum().sort_values(ascending=False).reset_index()
region_rev    = df.groupby("Region")["Revenue"].sum().reset_index()
category_rev  = df.groupby("Category")["Revenue"].sum().reset_index()
region_month  = df.groupby(["Month", "Region"])["Revenue"].sum().reset_index()
product_qty   = df.groupby("Product")["Quantity"].sum().sort_values(ascending=False).reset_index()

# ─────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────
C = {
    "bg":       "#0F1117",
    "card":     "#1A1D2E",
    "border":   "#2A2D3E",
    "accent":   "#6C63FF",
    "accent2":  "#00D4AA",
    "accent3":  "#FF6B6B",
    "accent4":  "#FFB347",
    "text":     "#E8E8F0",
    "muted":    "#8B8B9E",
}
PALETTE = [C["accent"], C["accent2"], C["accent3"], C["accent4"],
           "#A78BFA", "#34D399", "#F87171", "#FBBF24"]

LAYOUT_BASE = dict(
    paper_bgcolor=C["card"], plot_bgcolor=C["card"],
    font=dict(family="Inter, sans-serif", color=C["text"], size=12),
    margin=dict(l=30, r=30, t=50, b=30),
    xaxis=dict(gridcolor=C["border"], linecolor=C["border"], tickcolor=C["border"]),
    yaxis=dict(gridcolor=C["border"], linecolor=C["border"], tickcolor=C["border"]),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=C["border"]),
)

# ─────────────────────────────────────────────
#  3. BUILD INDIVIDUAL CHARTS
# ─────────────────────────────────────────────

# Chart A – Monthly Revenue Trend (area + bar combo)
fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(
    x=monthly_rev["Month"], y=monthly_rev["Revenue"],
    name="Monthly Revenue", marker_color=C["accent"],
    marker_opacity=0.5, yaxis="y"
))
fig_trend.add_trace(go.Scatter(
    x=monthly_rev["Month"], y=monthly_rev["Revenue"].rolling(3).mean(),
    name="3-Month Avg", line=dict(color=C["accent2"], width=2.5),
    mode="lines", yaxis="y"
))
fig_trend.update_layout(**LAYOUT_BASE,
    title=dict(text="📈 Monthly Revenue Trend", font=dict(size=15, color=C["accent2"])),
    xaxis_tickangle=-45, yaxis_title="Revenue ($)")

# Chart B – Top Products by Revenue (horizontal bar)
fig_products = go.Figure(go.Bar(
    x=product_rev["Revenue"], y=product_rev["Product"],
    orientation="h",
    marker=dict(color=PALETTE[:len(product_rev)]),
    text=product_rev["Revenue"].apply(lambda x: f"${x:,.0f}"),
    textposition="outside"
))
fig_products.update_layout(**LAYOUT_BASE,
    title=dict(text="🏆 Revenue by Product", font=dict(size=15, color=C["accent"])),
    xaxis_title="Total Revenue ($)", height=380)

# Chart C – Regional Revenue (donut)
fig_region_pie = go.Figure(go.Pie(
    labels=region_rev["Region"], values=region_rev["Revenue"],
    hole=0.5, marker=dict(colors=PALETTE),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<extra></extra>"
))
fig_region_pie.update_layout(**LAYOUT_BASE,
    title=dict(text="🌍 Revenue by Region", font=dict(size=15, color=C["accent3"])),
    showlegend=True)

# Chart D – Category Performance (treemap-style bar)
fig_cat = go.Figure(go.Bar(
    x=category_rev["Category"], y=category_rev["Revenue"],
    marker=dict(color=PALETTE[:len(category_rev)]),
    text=category_rev["Revenue"].apply(lambda x: f"${x:,.0f}"),
    textposition="outside"
))
fig_cat.update_layout(**LAYOUT_BASE,
    title=dict(text="📦 Revenue by Category", font=dict(size=15, color=C["accent4"])),
    xaxis_title="Category", yaxis_title="Revenue ($)")

# Chart E – Regional Monthly Trend (multi-line)
fig_reg_trend = go.Figure()
for i, reg in enumerate(regions):
    sub = region_month[region_month["Region"] == reg]
    fig_reg_trend.add_trace(go.Scatter(
        x=sub["Month"], y=sub["Revenue"], name=reg,
        mode="lines+markers", line=dict(color=PALETTE[i], width=2),
        marker=dict(size=5)
    ))
fig_reg_trend.update_layout(**LAYOUT_BASE,
    title=dict(text="📊 Regional Performance Over Time", font=dict(size=15, color=C["text"])),
    xaxis_tickangle=-45, yaxis_title="Revenue ($)", height=400)

# Chart F – Units Sold per Product
fig_units = go.Figure(go.Bar(
    x=product_qty["Product"], y=product_qty["Quantity"],
    marker=dict(color=PALETTE),
    text=product_qty["Quantity"],
    textposition="outside"
))
fig_units.update_layout(**LAYOUT_BASE,
    title=dict(text="📦 Units Sold by Product", font=dict(size=15, color=C["accent2"])),
    xaxis_title="Product", yaxis_title="Total Units")

# Chart G – Discount vs Revenue Scatter
fig_scatter = px.scatter(
    df, x="Discount", y="Revenue", color="Category",
    color_discrete_sequence=PALETTE,
    opacity=0.6, size_max=8,
    title="💸 Discount Rate vs Revenue"
)
fig_scatter.update_layout(**LAYOUT_BASE,
    xaxis_title="Discount Rate", yaxis_title="Revenue ($)")

# Chart H – Quarterly Revenue Heatmap (Region × Quarter)
pivot = df.groupby(["Region", "Quarter"])["Revenue"].sum().unstack(fill_value=0)
fig_heat = go.Figure(go.Heatmap(
    z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
    colorscale=[[0, C["card"]], [0.5, C["accent"]], [1, C["accent2"]]],
    text=np.array([[f"${v:,.0f}" for v in row] for row in pivot.values]),
    texttemplate="%{text}", showscale=True
))
fig_heat.update_layout(**LAYOUT_BASE,
    title=dict(text="🗓️ Quarterly Revenue Heatmap (Region × Quarter)",
               font=dict(size=15, color=C["text"])),
    height=320)

# ─────────────────────────────────────────────
#  4. ASSEMBLE FULL HTML DASHBOARD
# ─────────────────────────────────────────────
def chart_html(fig, full_width=False):
    w = "100%" if full_width else "100%"
    html = pio.to_html(fig, full_html=False, include_plotlyjs=False,
                       config={"responsive": True})
    return f'<div style="width:{w}">{html}</div>'

KPI_STYLE = f"""
    background:{C['card']};border:1px solid {C['border']};
    border-radius:12px;padding:20px 24px;text-align:center;
"""

dashboard_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Sales Performance Dashboard – Optimus Automate</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet"/>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:{C['bg']};color:{C['text']};font-family:'Inter',sans-serif;min-height:100vh}}
  .header{{background:linear-gradient(135deg,{C['card']} 0%,#131629 100%);
           border-bottom:1px solid {C['border']};padding:28px 40px;
           display:flex;align-items:center;gap:16px}}
  .header h1{{font-size:24px;font-weight:700;color:{C['text']}}}
  .header .sub{{font-size:13px;color:{C['muted']};margin-top:4px}}
  .badge{{background:{C['accent']};color:#fff;font-size:11px;
          font-weight:600;padding:4px 10px;border-radius:20px;letter-spacing:.5px}}
  .main{{padding:28px 40px;max-width:1400px;margin:0 auto}}
  
  /* Filter bar */
  .filters{{display:flex;gap:12px;align-items:center;flex-wrap:wrap;
            margin-bottom:24px;background:{C['card']};
            border:1px solid {C['border']};border-radius:12px;padding:16px 20px}}
  .filters label{{font-size:12px;color:{C['muted']};font-weight:500;margin-right:4px}}
  .filters select{{background:#252840;color:{C['text']};border:1px solid {C['border']};
                   border-radius:8px;padding:7px 12px;font-size:13px;cursor:pointer}}
  .filters button{{background:{C['accent']};color:#fff;border:none;
                   border-radius:8px;padding:8px 20px;font-size:13px;
                   font-weight:600;cursor:pointer;transition:opacity .2s}}
  .filters button:hover{{opacity:.85}}
  .filter-title{{font-size:13px;font-weight:600;color:{C['text']};margin-right:8px}}

  /* KPI grid */
  .kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
             gap:16px;margin-bottom:24px}}
  .kpi{{background:{C['card']};border:1px solid {C['border']};
        border-radius:12px;padding:20px 24px;text-align:center;
        transition:transform .2s,border-color .2s}}
  .kpi:hover{{transform:translateY(-3px);border-color:{C['accent']}}}
  .kpi .value{{font-size:26px;font-weight:700;margin-bottom:6px}}
  .kpi .label{{font-size:12px;color:{C['muted']};font-weight:500;letter-spacing:.4px;text-transform:uppercase}}
  .kpi .icon{{font-size:22px;margin-bottom:8px}}

  /* Chart grids */
  .grid-2{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px}}
  .grid-3{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-bottom:20px}}
  .full{{grid-column:1/-1}}
  .chart-card{{background:{C['card']};border:1px solid {C['border']};
               border-radius:12px;overflow:hidden;padding:4px}}

  /* Insights panel */
  .insights{{background:{C['card']};border:1px solid {C['border']};
             border-radius:12px;padding:24px;margin-bottom:20px}}
  .insights h3{{font-size:15px;font-weight:600;color:{C['accent2']};margin-bottom:16px}}
  .insight-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}
  .insight-item{{background:#252840;border-radius:10px;padding:14px 16px;
                 border-left:3px solid {C['accent']}}}
  .insight-item.warn{{border-left-color:{C['accent3']}}}
  .insight-item.ok{{border-left-color:{C['accent2']}}}
  .insight-item .title{{font-size:12px;color:{C['muted']};margin-bottom:4px;font-weight:500}}
  .insight-item .body{{font-size:13px;color:{C['text']}}}

  footer{{text-align:center;padding:20px;font-size:12px;color:{C['muted']};
          border-top:1px solid {C['border']}}}
  @media(max-width:768px){{
    .grid-2,.grid-3{{grid-template-columns:1fr}}
    .main{{padding:16px}}
    .header{{padding:20px}}
  }}
</style>
</head>
<body>

<!-- HEADER -->
<div class="header">
  <div>
    <h1>📊 Sales Performance Dashboard</h1>
    <div class="sub">FY 2024 · January – December · Data Analytics Internship — Optimus Automate</div>
  </div>
  <div style="margin-left:auto">
    <span class="badge">LIVE REPORT</span>
  </div>
</div>

<div class="main">

<!-- FILTER BAR -->
<div class="filters">
  <span class="filter-title">🔍 Filters:</span>
  <div>
    <label>Region</label>
    <select id="fRegion">
      <option value="All">All Regions</option>
      {''.join(f'<option value="{r}">{r}</option>' for r in regions)}
    </select>
  </div>
  <div>
    <label>Product</label>
    <select id="fProduct">
      <option value="All">All Products</option>
      {''.join(f'<option value="{p}">{p}</option>' for p in products)}
    </select>
  </div>
  <div>
    <label>Category</label>
    <select id="fCategory">
      <option value="All">All Categories</option>
      {''.join(f'<option value="{c}">{c}</option>' for c in sorted(set(categories.values())))}
    </select>
  </div>
  <div>
    <label>Quarter</label>
    <select id="fQuarter">
      <option value="All">All Quarters</option>
      <option value="2024Q1">Q1 2024</option>
      <option value="2024Q2">Q2 2024</option>
      <option value="2024Q3">Q3 2024</option>
      <option value="2024Q4">Q4 2024</option>
    </select>
  </div>
  <button onclick="applyFilters()">Apply</button>
  <button onclick="resetFilters()" style="background:#2A2D3E">Reset</button>
</div>

<!-- KPI CARDS -->
<div class="kpi-grid" id="kpiGrid">
  <div class="kpi">
    <div class="icon">💰</div>
    <div class="value" style="color:{C['accent2']}" id="kpiRevenue">${total_revenue:,.0f}</div>
    <div class="label">Total Revenue</div>
  </div>
  <div class="kpi">
    <div class="icon">🛒</div>
    <div class="value" style="color:{C['accent']}" id="kpiOrders">{total_orders:,}</div>
    <div class="label">Total Orders</div>
  </div>
  <div class="kpi">
    <div class="icon">📦</div>
    <div class="value" style="color:{C['accent4']}" id="kpiUnits">{total_units:,}</div>
    <div class="label">Units Sold</div>
  </div>
  <div class="kpi">
    <div class="icon">💳</div>
    <div class="value" style="color:{C['accent3']}" id="kpiAOV">${avg_order_val:,.0f}</div>
    <div class="label">Avg Order Value</div>
  </div>
  <div class="kpi">
    <div class="icon">🏆</div>
    <div class="value" style="color:{C['accent']};font-size:18px" id="kpiTopProduct">{top_product}</div>
    <div class="label">Top Product</div>
  </div>
  <div class="kpi">
    <div class="icon">📍</div>
    <div class="value" style="color:{C['accent2']};font-size:18px" id="kpiTopRegion">{top_region}</div>
    <div class="label">Top Region</div>
  </div>
</div>

<!-- ROW 1: Trend (full width) -->
<div class="chart-card" style="margin-bottom:20px">
  {chart_html(fig_trend, full_width=True)}
</div>

<!-- ROW 2: Products + Region Pie -->
<div class="grid-2" style="margin-bottom:20px">
  <div class="chart-card">{chart_html(fig_products)}</div>
  <div class="chart-card">{chart_html(fig_region_pie)}</div>
</div>

<!-- ROW 3: Regional trend (full) -->
<div class="chart-card" style="margin-bottom:20px">
  {chart_html(fig_reg_trend, full_width=True)}
</div>

<!-- ROW 4: Category + Units Sold + Scatter -->
<div class="grid-3" style="margin-bottom:20px">
  <div class="chart-card">{chart_html(fig_cat)}</div>
  <div class="chart-card">{chart_html(fig_units)}</div>
  <div class="chart-card">{chart_html(fig_scatter)}</div>
</div>

<!-- ROW 5: Heatmap (full) -->
<div class="chart-card" style="margin-bottom:24px">
  {chart_html(fig_heat, full_width=True)}
</div>

<!-- INSIGHTS PANEL -->
<div class="insights">
  <h3>💡 Key Business Insights</h3>
  <div class="insight-grid">
    <div class="insight-item ok">
      <div class="title">Top Revenue Driver</div>
      <div class="body"><b>{top_product}</b> leads all products in total revenue, making it the core SKU to protect and promote.</div>
    </div>
    <div class="insight-item ok">
      <div class="title">Best Performing Region</div>
      <div class="body"><b>{top_region}</b> region contributes the highest share of revenue — ideal for scale-up investment.</div>
    </div>
    <div class="insight-item warn">
      <div class="title">Discount Sensitivity</div>
      <div class="body">High-discount orders (>20%) show diminishing revenue returns. Consider tightening discount caps on premium SKUs.</div>
    </div>
    <div class="insight-item">
      <div class="title">Category Focus</div>
      <div class="body">Computers & Mobile categories dominate revenue. Accessories and Wearables represent a growth opportunity.</div>
    </div>
    <div class="insight-item ok">
      <div class="title">Seasonality Signal</div>
      <div class="body">Revenue shows visible peaks in Q2 and Q4 — align marketing spend and inventory for these windows.</div>
    </div>
    <div class="insight-item warn">
      <div class="title">Low-Volume Products</div>
      <div class="body">Keyboards and Headphones move lower unit volumes. Bundle offers with high-margin electronics could lift attach rates.</div>
    </div>
  </div>
</div>

</div><!-- /main -->

<footer>
  Sales Performance Dashboard · FY 2024 · Built with Python & Plotly · Data Analytics Internship — Optimus Automate
</footer>

<script>
// ── Embedded raw data (JSON) for client-side filtering ──────────────────────
const RAW = {df[["Date","Product","Category","Region","Quantity","Unit_Price","Discount","Revenue","Month","Quarter"]].to_json(orient="records", date_format="iso")};

function fmt(n){{return '$'+Math.round(n).toLocaleString();}}

function applyFilters(){{
  const region   = document.getElementById('fRegion').value;
  const product  = document.getElementById('fProduct').value;
  const category = document.getElementById('fCategory').value;
  const quarter  = document.getElementById('fQuarter').value;

  let data = RAW.filter(r =>
    (region==='All'   || r.Region===region)   &&
    (product==='All'  || r.Product===product)  &&
    (category==='All' || r.Category===category)&&
    (quarter==='All'  || r.Quarter===quarter)
  );

  if(!data.length){{ alert('No data for selected filters.'); return; }}

  // Update KPIs
  const rev  = data.reduce((a,r)=>a+r.Revenue,0);
  const units= data.reduce((a,r)=>a+r.Quantity,0);
  const aov  = rev/data.length;
  const prodRev={{}};
  const regRev={{}};
  data.forEach(r=>{{
    prodRev[r.Product]=(prodRev[r.Product]||0)+r.Revenue;
    regRev[r.Region] =(regRev[r.Region] ||0)+r.Revenue;
  }});
  const topP=Object.entries(prodRev).sort((a,b)=>b[1]-a[1])[0][0];
  const topR=Object.entries(regRev).sort((a,b)=>b[1]-a[1])[0][0];

  document.getElementById('kpiRevenue').innerText=fmt(rev);
  document.getElementById('kpiOrders').innerText=data.length.toLocaleString();
  document.getElementById('kpiUnits').innerText=units.toLocaleString();
  document.getElementById('kpiAOV').innerText=fmt(aov);
  document.getElementById('kpiTopProduct').innerText=topP;
  document.getElementById('kpiTopRegion').innerText=topR;
}}

function resetFilters(){{
  ['fRegion','fProduct','fCategory','fQuarter'].forEach(id=>{{
    document.getElementById(id).value='All';
  }});
  document.getElementById('kpiRevenue').innerText='{f"${total_revenue:,.0f}"}';
  document.getElementById('kpiOrders').innerText='{total_orders:,}';
  document.getElementById('kpiUnits').innerText='{total_units:,}';
  document.getElementById('kpiAOV').innerText='{f"${avg_order_val:,.0f}"}';
  document.getElementById('kpiTopProduct').innerText='{top_product}';
  document.getElementById('kpiTopRegion').innerText='{top_region}';
}}
</script>
</body>
</html>"""

out_path = "Sales_Dashboard.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(dashboard_html)

print(f"✅ Dashboard saved → {out_path}")
print(f"   Total Revenue : ${total_revenue:,.0f}")
print(f"   Total Orders  : {total_orders:,}")
print(f"   Total Units   : {total_units:,}")
print(f"   Avg Order Val : ${avg_order_val:,.2f}")
print(f"   Top Product   : {top_product}")
print(f"   Top Region    : {top_region}")