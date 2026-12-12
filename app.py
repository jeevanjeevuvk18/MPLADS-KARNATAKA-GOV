import base64, pathlib
import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go
import streamlit as st

A = pathlib.Path(__file__).parent / "assets"
G, DG, SG, IV, GO = "#173D32", "#102D25", "#245744", "#F7F5EE", "#D6B56D"
PAL = [G, GO, SG, "#8FAE9B", "#9C7C38"]
st.set_page_config("MPLADS Intelligence", "🏛️", layout="wide")

def uri(name):
    kind = "png" if name.endswith("png") else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode((A / name).read_bytes()).decode()

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;800&family=Manrope:wght@600;800&family=Inter:wght@400;600&family=Noto+Sans+Kannada:wght@600&display=swap');
.stApp{{background:{IV};color:{DG};font-family:Inter,sans-serif}}
h1,h2{{font-family:'Playfair Display',serif!important;color:{G}!important}}
h3{{font-family:Manrope,sans-serif!important;color:{G}!important}}
[data-testid=stSidebar]{{background:{G}}} [data-testid=stSidebar] *{{color:{IV}}}
[data-testid=stSidebar] [data-testid=stFileUploader] *{{color:{DG}}}
.head{{display:grid;grid-template-columns:110px 1fr 110px;align-items:center;text-align:center;gap:12px}}
.head img{{max-width:100%;max-height:110px;justify-self:center}}
.head h1{{margin:0;font-size:clamp(1.3rem,3.4vw,2.8rem)}}
.hero{{border-radius:22px;padding:110px 40px 48px;margin:18px 0;border-bottom:5px solid {GO};
background:linear-gradient(0deg,rgba(16,45,37,.95),rgba(16,45,37,.45)),url({uri('hero.jpg')}) center/cover}}
.hero div{{font-family:'Playfair Display',serif;font-weight:800;font-size:clamp(1.7rem,4vw,3.1rem);color:#fff;line-height:1.2}}
.hero p{{color:{GO};font-weight:600;margin-top:14px}}
.grid{{display:grid;gap:22px;margin-bottom:24px}}
.lead{{grid-template-columns:repeat(auto-fit,minmax(260px,1fr));max-width:820px;margin-inline:auto}}
.gal{{grid-template-columns:repeat(3,1fr)}}
.card{{background:#fff;border:2px solid {G};outline:1px solid {GO};outline-offset:4px;border-radius:18px;overflow:hidden;text-align:center;transition:transform .2s}}
.card:hover{{transform:translateY(-4px)}}
.lead img{{width:100%;aspect-ratio:3/4;object-fit:cover}}
.gal img{{width:100%;aspect-ratio:10/7;object-fit:cover}}
.card h3{{margin:0;padding:10px 12px 0;font-size:1.15rem}} .card p{{padding:4px 16px 14px;margin:0;font-size:.9rem}}
.role{{color:#8a6a24;font-weight:600}}
[data-testid=stMetric]{{background:#fff;border-left:5px solid {GO};border-radius:12px;padding:12px}}
@media(max-width:700px){{.gal{{grid-template-columns:1fr}}.head{{grid-template-columns:60px 1fr 50px}}}}
</style>""", unsafe_allow_html=True)

COLS = ["district","category","status","year","month","allocated","released","spent","progress"]
@st.cache_data
def demo():
    r = np.random.default_rng(7); n = 400
    d = pd.DataFrame({
        "district": r.choice(["Bengaluru Urban","Mysuru","Belagavi","Tumakuru","Kalaburagi","Dharwad","Ballari","Hassan"], n),
        "category": r.choice(["Roads","Bridges","Schools","Health","Water","Buildings"], n),
        "status": r.choice(["Completed","Ongoing","Pending","Approved","Delayed"], n, p=[.35,.3,.1,.1,.15]),
        "year": r.integers(2022, 2027, n), "month": r.integers(1, 13, n),
        "allocated": r.uniform(5, 80, n).round(2)})
    d["released"] = (d.allocated * r.uniform(.5, 1, n)).round(2)
    d["spent"] = (d.released * r.uniform(.4, 1, n)).round(2)
    d["progress"] = np.where(d.status == "Completed", 100, r.integers(0, 90, n))
    return d

with st.sidebar:
    st.header("🏛️ MPLADS")
    page = st.radio("Go to", ["🏠 Dashboard","👤 Leadership","📊 Analytics","🏗️ Gallery"])
    up = st.file_uploader("Project CSV (amounts in ₹ lakh)", type="csv")

df, is_demo = demo(), True
if up:
    new = pd.read_csv(up); new.columns = new.columns.str.lower().str.strip()
    miss = set(COLS) - set(new.columns)
    if miss: st.sidebar.error("Missing columns: " + ", ".join(sorted(miss)))
    else: df, is_demo = new, False

st.markdown(f"""<div class=head><img src="{uri('emblem.jpg')}" alt="Karnataka emblem">
<div><h1>PUBLIC WORKS DEPARTMENT</h1><b>MPLADS Project Monitoring &amp; Infrastructure Intelligence</b></div>
<img src="{uri('map.png')}" alt="Karnataka map"></div>""", unsafe_allow_html=True)

def style(f, title):
    f.update_layout(title=title, colorway=PAL, paper_bgcolor="#fff", plot_bgcolor="#fff",
        font=dict(family="Inter", color=DG), title_font=dict(family="Playfair Display", size=19),
        margin=dict(l=20, r=20, t=60, b=20), legend=dict(orientation="h", y=-.25))
    return f

def charts():
    s = df.status.value_counts().reset_index()
    cat = df.category.value_counts().reset_index()
    dist = df.groupby("district", as_index=False)[["allocated","spent"]].sum()
    spent, alloc = df.spent.sum(), df.allocated.sum()
    seq = dict(color_discrete_sequence=PAL)
    figs = [
      ("Project status", px.pie(s, names="status", values="count", hole=.6, **seq)),
      ("Average progress by month", px.line(df.groupby("month", as_index=False).progress.mean(), x="month", y="progress", markers=True, **seq)),
      ("Projects by district", px.bar(df.district.value_counts().reset_index(), x="district", y="count", **seq)),
      ("Allocation vs expenditure (₹ lakh)", px.bar(dist, x="district", y=["allocated","spent"], barmode="group", **seq)),
      ("Fund utilisation", px.pie(names=["Spent","Unspent"], values=[spent, max(alloc-spent,0)], hole=.6, **seq)),
      ("Completion by category (%)", px.bar(df.groupby("category", as_index=False).progress.mean(), x="progress", y="category", orientation="h", **seq)),
      ("Infrastructure categories", px.treemap(cat, path=["category"], values="count", **seq)),
      ("District financial performance", px.scatter(dist, x="allocated", y="spent", text="district", **seq)),
      ("Delayed projects by district", px.bar(df[df.status=="Delayed"].district.value_counts().reset_index(), x="district", y="count", color_discrete_sequence=[GO])),
      ("Year-wise development trend", px.area(df.groupby("year", as_index=False).size(), x="year", y="size", **seq))]
    cols = st.columns(2)
    for i, (t, f) in enumerate(figs):
        cols[i % 2].plotly_chart(style(f, t), use_container_width=True)

def leaders():
    people = [("cm.jpg","Shri D. K. Shivakumar","Hon'ble Chief Minister of Karnataka",
               "Heads the state government, leads the Cabinet and sets overall governance and development priorities."),
              ("minister.jpg","Shri Satish Jarkiholi","Hon'ble Minister for Public Works Department, Government of Karnataka",
               "Responsible for public works, including roads, bridges, government buildings and related infrastructure.")]
    st.header("Leadership")
    st.markdown("<div class='grid lead'>" + "".join(
        f"<div class=card><img src='{uri(i)}' alt='{n}'><h3>{n}</h3><p class=role>{r}</p><p>{d}</p></div>"
        for i,n,r,d in people) + "</div>", unsafe_allow_html=True)

def gallery():
    items = [("National and state highways","Asphalt paving on a divided highway."),("Rural roads","Road laying through a village."),
      ("Bridges and coastal links","Arch bridge and multi-lane approach."),("Government schools","School building at Halehalli."),
      ("Government hospitals","Hospital block under construction."),("Road paving","Paver machine and site crew."),
      ("Bridge construction","Girders and piers being built."),("Road widening","Concrete carriageway work."),
      ("Site inspection","Field review of ongoing works.")]
    st.header("Infrastructure development")
    st.markdown("<div class='grid gal'>" + "".join(
        f"<div class=card><img src='{uri(f'g{k}.jpg')}' alt='{t}'><h3>{t}</h3><p>{d}</p></div>"
        for k,(t,d) in enumerate(items,1)) + "</div>", unsafe_allow_html=True)
    st.caption("Representative photographs, not a record of MPLADS-funded works.")

if "Dashboard" in page:
    st.markdown("<div class=hero><div>Karnataka MPLADS Infrastructure Development &amp; Monitoring Portal</div><p>Project Lifecycle • District Intelligence • Financial Monitoring • Explainable Risk Screening</p></div>", unsafe_allow_html=True)
    if is_demo: st.warning("Demo data. Upload your project CSV in the sidebar to see real figures.")
    leaders()
    st.header("Project statistics")
    c = df.status.value_counts()
    kpi = [("Total projects", len(df))] + [(k, int(c.get(k,0))) for k in ["Approved","Ongoing","Completed","Pending","Delayed"]]
    a, r, s = df.allocated.sum(), df.released.sum(), df.spent.sum()
    kpi += [(n, f"₹{v/100:,.1f} Cr") for n,v in [("Allocated",a),("Released",r),("Expenditure",s),("Unspent release",r-s)]]
    for row in (kpi[:5], kpi[5:]):
        for col,(n,v) in zip(st.columns(5), row): col.metric(n, v)
    charts(); gallery()
elif "Leadership" in page: leaders()
elif "Analytics" in page: st.header("Reports and analytics"); charts()
else: gallery()
