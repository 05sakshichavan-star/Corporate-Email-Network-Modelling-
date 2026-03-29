"""
📧 Corporate Email Network Analyzer
Graph-based analysis of corporate communication patterns.
"""

import streamlit as st
import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from networkx.algorithms import community as nx_comm
import math, random, warnings, itertools
from collections import defaultdict

warnings.filterwarnings("ignore")

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Corporate Email Network Analyzer",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&family=IBM+Plex+Sans:wght@300;400;500;600;700&family=Playfair+Display:wght@700;800&display=swap');

:root {
  --bg0:       #0e1117;
  --bg1:       #161b27;
  --bg2:       #1c2334;
  --bg3:       #232d42;
  --amber:     #f5a623;
  --amber-dim: #c4831a;
  --gold:      #ffd166;
  --teal:      #2dd4bf;
  --rose:      #fb7185;
  --sky:       #38bdf8;
  --violet:    #a78bfa;
  --text:      #e2e8f4;
  --muted:     #6b7a99;
  --border:    rgba(245,166,35,0.18);
  --glow:      0 0 24px rgba(245,166,35,0.22);
}

html, body, [class*="css"] {
  font-family: 'IBM Plex Sans', sans-serif;
  background-color: var(--bg0) !important;
  color: var(--text) !important;
}
.stApp {
  background:
    radial-gradient(ellipse 60% 40% at 15% 10%, rgba(245,166,35,0.05) 0%, transparent 60%),
    radial-gradient(ellipse 50% 30% at 85% 90%, rgba(45,212,191,0.04) 0%, transparent 55%),
    var(--bg0) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #10141f 0%, var(--bg1) 100%) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

/* Hero */
.hero {
  position: relative; overflow: hidden;
  background: linear-gradient(135deg, var(--bg1) 0%, var(--bg2) 60%, var(--bg1) 100%);
  border: 1px solid var(--border);
  border-radius: 16px; padding: 2.2rem 2.8rem 1.8rem;
  margin-bottom: 1.4rem;
}
.hero::before {
  content: '';
  position: absolute; inset: 0;
  background: repeating-linear-gradient(
    90deg, transparent, transparent 60px,
    rgba(245,166,35,0.025) 60px, rgba(245,166,35,0.025) 61px
  ),
  repeating-linear-gradient(
    0deg, transparent, transparent 60px,
    rgba(245,166,35,0.025) 60px, rgba(245,166,35,0.025) 61px
  );
  pointer-events: none;
}
.hero::after {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 3px;
  background: linear-gradient(90deg, transparent 0%, var(--amber) 30%, var(--gold) 60%, transparent 100%);
}
.hero-title {
  font-family: 'Playfair Display', serif;
  font-size: 2.5rem; font-weight: 800; line-height: 1.1;
  color: var(--text); margin: 0;
}
.hero-title span { color: var(--amber); }
.hero-sub {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.78rem; font-weight: 600;
  color: var(--amber); letter-spacing: 0.18em;
  text-transform: uppercase; margin: 0.5rem 0 0.9rem;
}
.hero-desc { font-size: 0.92rem; color: var(--muted); max-width: 620px; line-height: 1.65; margin: 0; }
.badge {
  display: inline-block;
  background: rgba(245,166,35,0.1); border: 1px solid rgba(245,166,35,0.28);
  color: var(--amber); border-radius: 4px;
  padding: 0.18rem 0.65rem; font-size: 0.72rem;
  font-family: 'IBM Plex Mono', monospace; margin: 0.35rem 0.25rem 0 0;
}

/* KPI Cards */
.kpi {
  background: var(--bg1); border: 1px solid var(--border);
  border-radius: 12px; padding: 1.1rem 1.3rem;
  position: relative; overflow: hidden;
  transition: transform 0.18s, box-shadow 0.18s;
}
.kpi:hover { transform: translateY(-2px); box-shadow: var(--glow); }
.kpi-top {
  position: absolute; top: 0; left: 0; right: 0; height: 2px;
}
.kpi.amber .kpi-top  { background: linear-gradient(90deg, var(--amber-dim), var(--amber)); }
.kpi.teal  .kpi-top  { background: linear-gradient(90deg, #14b8a6, var(--teal)); }
.kpi.rose  .kpi-top  { background: linear-gradient(90deg, #e11d48, var(--rose)); }
.kpi.sky   .kpi-top  { background: linear-gradient(90deg, #0284c7, var(--sky)); }
.kpi.violet .kpi-top { background: linear-gradient(90deg, #7c3aed, var(--violet)); }
.kpi.gold  .kpi-top  { background: linear-gradient(90deg, var(--amber), var(--gold)); }
.kpi-label { font-size: 0.68rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 0.35rem; }
.kpi.amber  .kpi-label { color: var(--amber); }
.kpi.teal   .kpi-label { color: var(--teal); }
.kpi.rose   .kpi-label { color: var(--rose); }
.kpi.sky    .kpi-label { color: var(--sky); }
.kpi.violet .kpi-label { color: var(--violet); }
.kpi.gold   .kpi-label { color: var(--gold); }
.kpi-val { font-family: 'IBM Plex Mono', monospace; font-size: 1.85rem; font-weight: 700; line-height: 1; color: var(--text); }
.kpi-sub { font-size: 0.72rem; color: var(--muted); margin-top: 0.22rem; }

/* Section headers */
.sec-hdr {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.75rem; font-weight: 700;
  color: var(--amber); letter-spacing: 0.16em;
  text-transform: uppercase; margin: 0 0 0.9rem;
  display: flex; align-items: center; gap: 0.5rem;
}
.sec-hdr::after {
  content: ''; flex: 1; height: 1px;
  background: linear-gradient(90deg, rgba(245,166,35,0.4), transparent);
  margin-left: 0.5rem;
}

/* Cards */
.card {
  background: var(--bg1); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px; padding: 1.4rem;
  margin-bottom: 0.9rem;
}
.insight {
  background: rgba(245,166,35,0.06);
  border-left: 3px solid var(--amber);
  border-radius: 0 8px 8px 0;
  padding: 0.8rem 1rem; font-size: 0.84rem;
  line-height: 1.6; margin: 0.7rem 0;
}
.warn-box {
  background: rgba(251,113,133,0.07);
  border-left: 3px solid var(--rose);
  border-radius: 0 8px 8px 0;
  padding: 0.8rem 1rem; font-size: 0.84rem;
  line-height: 1.6; margin: 0.7rem 0;
}
.success-box {
  background: rgba(45,212,191,0.07);
  border-left: 3px solid var(--teal);
  border-radius: 0 8px 8px 0;
  padding: 0.8rem 1rem; font-size: 0.84rem;
  line-height: 1.6; margin: 0.7rem 0;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg2) !important;
  border-bottom: 1px solid var(--border) !important;
  border-radius: 10px 10px 0 0; gap: 0; padding: 0.25rem 0.4rem;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--muted) !important;
  font-family: 'IBM Plex Sans', sans-serif !important;
  font-size: 0.82rem !important; font-weight: 500 !important;
  border-radius: 6px !important; padding: 0.45rem 1rem !important;
}
.stTabs [aria-selected="true"] {
  background: rgba(245,166,35,0.12) !important;
  color: var(--amber) !important;
  box-shadow: 0 0 10px rgba(245,166,35,0.15) !important;
}
.stTabs [data-baseweb="tab-panel"] {
  background: var(--bg2) !important;
  border: 1px solid var(--border) !important;
  border-top: none !important;
  border-radius: 0 0 12px 12px !important;
  padding: 1.4rem !important;
}

/* Buttons */
.stButton > button {
  background: linear-gradient(135deg, rgba(245,166,35,0.15), rgba(255,209,102,0.1)) !important;
  border: 1px solid var(--amber) !important;
  color: var(--amber) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-weight: 600 !important; font-size: 0.78rem !important;
  letter-spacing: 0.06em !important; border-radius: 6px !important;
  padding: 0.55rem 1.4rem !important;
}
.stButton > button:hover {
  background: linear-gradient(135deg, rgba(245,166,35,0.28), rgba(255,209,102,0.18)) !important;
  box-shadow: 0 0 14px rgba(245,166,35,0.3) !important;
}

/* Sliders */
.stSlider > div > div > div > div { background: var(--amber) !important; }

/* Sidebar label */
.sb-label {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem; font-weight: 700;
  color: var(--amber); letter-spacing: 0.14em;
  text-transform: uppercase; margin: 0.8rem 0 0.25rem;
}

/* Footer */
.footer {
  margin-top: 2.5rem; padding: 1.4rem;
  border-top: 1px solid rgba(245,166,35,0.15);
  text-align: center; font-size: 0.76rem; color: var(--muted);
}
.footer a { color: var(--amber); text-decoration: none; }

/* Legend pills */
.lp {
  display: inline-flex; align-items: center; gap: 5px;
  background: rgba(255,255,255,0.04); border-radius: 4px;
  padding: 3px 10px; font-size: 0.76rem; margin: 2px;
}
.ld { width: 9px; height: 9px; border-radius: 2px; display: inline-block; }
</style>
""", unsafe_allow_html=True)

# ─── CONSTANTS ────────────────────────────────────────────────────────────────
DEPARTMENTS = ["Engineering", "Sales", "Marketing", "Finance", "HR", "Operations", "Legal"]
DEPT_COLORS = {
    "Engineering": "#38bdf8", "Sales": "#f5a623",    "Marketing": "#a78bfa",
    "Finance":     "#2dd4bf", "HR":    "#fb7185",     "Operations": "#4ade80",
    "Legal":       "#ffd166",
}
ROLES = ["Employee", "Senior Employee", "Manager", "Director", "VP", "C-Suite"]
VOL_MAP = {"Low": 1.0, "Medium": 2.5, "High": 5.0}
PERIOD_DAYS = {"Week": 7, "Month": 30, "Quarter": 90}

PLOT_BG   = "rgba(0,0,0,0)"
PAPER_BG  = "rgba(0,0,0,0)"
GRID_CLR  = "rgba(255,255,255,0.06)"
FONT_CFG  = dict(family="IBM Plex Sans", color="#e2e8f4")
AXIS_CFG  = dict(gridcolor=GRID_CLR, zerolinecolor=GRID_CLR, showgrid=True)

# ─── NETWORK GENERATION ───────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def generate_corporate_network(n_employees: int, n_levels: int,
                                vol_mult: float, period_days: int,
                                seed: int = 42):
    rng = random.Random(seed)
    np.random.seed(seed)

    G = nx.DiGraph()
    node_meta = {}
    node_id   = 0

    dept_list = DEPARTMENTS[:max(3, min(7, n_employees // 40 + 2))]
    n_depts   = len(dept_list)

    # ── Build hierarchy ──────────────────────────────────────────────────────
    # Level 0: CEO
    G.add_node(node_id)
    node_meta[node_id] = {
        "name":  "CEO",
        "dept":  dept_list[0],
        "level": n_levels - 1,
        "role":  "C-Suite",
        "email": "ceo@corp.com",
    }
    ceo_id = node_id; node_id += 1

    level_nodes = {n_levels - 1: [ceo_id]}

    # Build levels top → bottom
    # Determine nodes per level (geometric growth)
    level_sizes = {}
    remaining   = n_employees - 1
    for lv in range(n_levels - 2, -1, -1):
        ratio  = max(2, int(n_employees ** (1 / (n_levels - 1))))
        budget = min(remaining, max(1, int(n_employees * (lv + 1) / sum(range(n_levels)))))
        budget = max(1, min(budget, remaining))
        if lv == 0:
            budget = remaining
        level_sizes[lv] = budget
        remaining -= budget
        if remaining <= 0:
            break

    # Assign roles to levels
    role_map = {}
    if n_levels >= 5:
        role_map = {0: "Employee", 1: "Senior Employee", 2: "Manager",
                    3: "Director", 4: "VP", 5: "C-Suite"}
    elif n_levels == 4:
        role_map = {0: "Employee", 1: "Manager", 2: "Director", 3: "C-Suite"}
    elif n_levels == 3:
        role_map = {0: "Employee", 1: "Manager", 2: "C-Suite"}
    else:
        role_map = {i: ROLES[min(i, len(ROLES)-1)] for i in range(n_levels)}

    for lv in range(n_levels - 2, -1, -1):
        if lv not in level_sizes:
            continue
        parent_level = lv + 1
        parents      = level_nodes.get(parent_level, [ceo_id])
        n_new        = level_sizes[lv]
        new_nodes    = []
        for i in range(n_new):
            dept = dept_list[rng.randint(0, n_depts - 1)]
            G.add_node(node_id)
            node_meta[node_id] = {
                "name":  f"{role_map.get(lv, 'Employee')}_{node_id}",
                "dept":  dept,
                "level": lv,
                "role":  role_map.get(lv, "Employee"),
                "email": f"emp{node_id}@corp.com",
            }
            # Connect to a parent
            parent = parents[i % len(parents)]
            weight = rng.randint(5, 30)
            G.add_edge(parent, node_id,   weight=weight, email_count=weight)
            G.add_edge(node_id, parent,   weight=rng.randint(2, 15), email_count=rng.randint(2, 15))
            new_nodes.append(node_id)
            node_id += 1
        level_nodes[lv] = new_nodes

    # ── Add cross-dept & peer edges (random emails) ───────────────────────────
    all_nodes = list(G.nodes())
    target_edges = int(n_employees * vol_mult * period_days * 0.12)
    added = 0
    max_tries = target_edges * 8
    attempt   = 0

    while added < target_edges and attempt < max_tries:
        attempt += 1
        u = rng.choice(all_nodes)
        v = rng.choice(all_nodes)
        if u == v:
            continue
        w = rng.randint(1, int(20 * vol_mult))
        if G.has_edge(u, v):
            G[u][v]["weight"]      += w
            G[u][v]["email_count"] += w
        else:
            G.add_edge(u, v, weight=w, email_count=w)
        added += 1

    # Set node attributes
    nx.set_node_attributes(G, node_meta)

    return G, node_meta, dept_list


@st.cache_data(show_spinner=False)
def compute_centralities(n_employees, n_levels, vol_mult, period_days, seed=42):
    G, node_meta, dept_list = generate_corporate_network(
        n_employees, n_levels, vol_mult, period_days, seed)

    cent = {}
    cent["degree"]      = nx.degree_centrality(G)
    cent["in_degree"]   = nx.in_degree_centrality(G)
    cent["out_degree"]  = nx.out_degree_centrality(G)

    # Betweenness on undirected for speed on large graphs
    Gu = G.to_undirected()
    if n_employees <= 500:
        cent["betweenness"] = nx.betweenness_centrality(G, normalized=True, weight="weight")
        cent["closeness"]   = nx.closeness_centrality(G)
        try:
            cent["eigenvector"] = nx.eigenvector_centrality(G, max_iter=500, weight="weight")
        except Exception:
            cent["eigenvector"] = {n: 0.0 for n in G.nodes()}
    else:
        k = min(200, n_employees // 5)
        cent["betweenness"] = nx.betweenness_centrality(G, k=k, normalized=True)
        cent["closeness"]   = nx.closeness_centrality(G)
        cent["eigenvector"] = {n: 0.0 for n in G.nodes()}

    cent["pagerank"] = nx.pagerank(G, weight="weight", max_iter=300)

    rows = []
    for node in G.nodes():
        m = node_meta.get(node, {})
        rows.append({
            "node_id":    node,
            "name":       m.get("name", f"Node {node}"),
            "dept":       m.get("dept", "Unknown"),
            "role":       m.get("role", "Employee"),
            "level":      m.get("level", 0),
            "degree":     round(cent["degree"].get(node, 0), 4),
            "in_degree":  round(cent["in_degree"].get(node, 0), 4),
            "out_degree": round(cent["out_degree"].get(node, 0), 4),
            "betweenness":round(cent["betweenness"].get(node, 0), 4),
            "closeness":  round(cent["closeness"].get(node, 0), 4),
            "eigenvector":round(cent["eigenvector"].get(node, 0), 4),
            "pagerank":   round(cent["pagerank"].get(node, 0), 6),
        })
    df = pd.DataFrame(rows)
    return G, node_meta, dept_list, cent, df


@st.cache_data(show_spinner=False)
def detect_communities(n_employees, n_levels, vol_mult, period_days, seed=42):
    G, node_meta, dept_list, cent, df = compute_centralities(
        n_employees, n_levels, vol_mult, period_days, seed)
    Gu = G.to_undirected()
    try:
        comms = list(nx_comm.greedy_modularity_communities(Gu, weight="weight"))
    except Exception:
        comms = list(nx_comm.label_propagation_communities(Gu))
    comm_map = {}
    for i, c in enumerate(comms):
        for node in c:
            comm_map[node] = i
    return G, node_meta, dept_list, cent, df, comms, comm_map


# ─── PLOT HELPERS ─────────────────────────────────────────────────────────────

def base_layout(title="", height=420):
    return dict(
        title=dict(text=title, font=dict(family="IBM Plex Mono", size=12, color="#f5a623")),
        paper_bgcolor=PAPER_BG, plot_bgcolor=PLOT_BG,
        font=FONT_CFG, height=height,
        margin=dict(l=50, r=30, t=55, b=45),
        legend=dict(bgcolor="rgba(22,27,39,0.9)", bordercolor="rgba(245,166,35,0.2)", borderwidth=1),
    )

def network_graph_fig(G, node_meta, dept_list, cent, layout_nodes=250, seed=42):
    """Build force-directed Plotly network scatter."""
    nodes_to_show = list(G.nodes())
    if len(nodes_to_show) > layout_nodes:
        # Sample: keep top-degree + random sample
        deg = dict(G.degree())
        top = sorted(deg, key=lambda x: deg[x], reverse=True)[:layout_nodes // 4]
        rest = [n for n in nodes_to_show if n not in top]
        random.seed(seed)
        rest_sample = random.sample(rest, min(layout_nodes - len(top), len(rest)))
        nodes_to_show = top + rest_sample

    Gs = G.subgraph(nodes_to_show).copy()
    pos = nx.spring_layout(Gs, seed=seed, k=2.0 / math.sqrt(max(len(nodes_to_show), 1)),
                           iterations=40, weight="weight")

    # Edges
    edge_x, edge_y = [], []
    for u, v in Gs.edges():
        if u in pos and v in pos:
            x0, y0 = pos[u]; x1, y1 = pos[v]
            edge_x += [x0, x1, None]; edge_y += [y0, y1, None]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line=dict(width=0.35, color="rgba(255,255,255,0.09)"),
        hoverinfo="none", name="Emails", showlegend=False,
    ))

    max_deg = max(dict(Gs.degree()).values()) if Gs.number_of_nodes() > 0 else 1

    for dept in dept_list:
        dnodes = [n for n in Gs.nodes() if node_meta.get(n, {}).get("dept") == dept and n in pos]
        if not dnodes:
            continue
        xs = [pos[n][0] for n in dnodes]
        ys = [pos[n][1] for n in dnodes]
        sizes = [max(4, min(22, 4 + 18 * Gs.degree(n) / max_deg)) for n in dnodes]
        texts = [
            f"<b>{node_meta.get(n,{}).get('name','?')}</b><br>"
            f"Dept: {node_meta.get(n,{}).get('dept','?')}<br>"
            f"Role: {node_meta.get(n,{}).get('role','?')}<br>"
            f"Degree: {Gs.degree(n)}<br>"
            f"PageRank: {cent.get('pagerank',{}).get(n,0):.4f}"
            for n in dnodes
        ]
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers",
            marker=dict(size=sizes, color=DEPT_COLORS.get(dept, "#aaa"),
                        opacity=0.87, line=dict(width=0.5, color="rgba(0,0,0,0.4)")),
            text=texts, hoverinfo="text", name=dept,
        ))

    fig.update_layout(
        **base_layout(f"Corporate Email Network  ({Gs.number_of_nodes()} nodes, {Gs.number_of_edges()} edges)", 530),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        showlegend=True,
    )
    return fig


def centrality_table(df_cent, top_n=20):
    top = df_cent.nlargest(top_n, "degree").copy()
    display_cols = ["name", "dept", "role", "degree", "in_degree", "out_degree",
                    "betweenness", "closeness", "eigenvector", "pagerank"]
    return top[display_cols].reset_index(drop=True)


def radar_chart(df_cent, nodes, cent_cols):
    fig = go.Figure()
    colors = ["#f5a623", "#2dd4bf", "#fb7185", "#38bdf8", "#a78bfa"]
    for i, (_, row) in enumerate(nodes.iterrows()):
        vals = [row[c] for c in cent_cols]
        vals_norm = [v / max(df_cent[c].max(), 1e-9) for v, c in zip(vals, cent_cols)]
        fig.add_trace(go.Scatterpolar(
            r=vals_norm + [vals_norm[0]],
            theta=cent_cols + [cent_cols[0]],
            fill="toself", name=row["name"],
            line=dict(color=colors[i % len(colors)], width=2),
            fillcolor=colors[i % len(colors)].replace("#", "rgba(").replace(")", ",0.12)") if False else colors[i % len(colors)],
            opacity=0.7,
        ))
    fig.update_layout(
        **base_layout("Centrality Radar — Top Nodes", 420),
        polar=dict(
            bgcolor="rgba(22,27,39,0.8)",
            radialaxis=dict(showticklabels=False, gridcolor=GRID_CLR, linecolor=GRID_CLR),
            angularaxis=dict(gridcolor=GRID_CLR, linecolor=GRID_CLR),
        ),
    )
    return fig


def centrality_heatmap(df_cent, cols):
    corr = df_cent[cols].corr()
    fig  = go.Figure(go.Heatmap(
        z=corr.values, x=cols, y=cols,
        colorscale=[[0, "#161b27"], [0.5, "#c4831a"], [1, "#ffd166"]],
        text=corr.round(2).values,
        texttemplate="%{text}", hoverongaps=False,
        colorbar=dict(tickfont=dict(color="#e2e8f4")),
    ))
    fig.update_layout(**base_layout("Centrality Correlation Heatmap", 360),
                      xaxis=dict(tickfont=dict(size=11)),
                      yaxis=dict(tickfont=dict(size=11)))
    return fig


def sankey_dept_flow(G, node_meta, dept_list):
    dept_idx = {d: i for i, d in enumerate(dept_list)}
    flows    = defaultdict(int)
    for u, v, data in G.edges(data=True):
        du = node_meta.get(u, {}).get("dept")
        dv = node_meta.get(v, {}).get("dept")
        if du and dv and du != dv:
            flows[(du, dv)] += data.get("weight", 1)

    sources, targets, values, colors = [], [], [], []
    for (src, tgt), val in flows.items():
        if src in dept_idx and tgt in dept_idx:
            sources.append(dept_idx[src])
            targets.append(dept_idx[tgt])
            values.append(val)

    node_colors = [DEPT_COLORS.get(d, "#888") for d in dept_list]
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(
            pad=20, thickness=22,
            line=dict(color="rgba(0,0,0,0.4)", width=0.5),
            label=dept_list, color=node_colors,
        ),
        link=dict(source=sources, target=targets, value=values,
                  color="rgba(245,166,35,0.18)"),
    ))
    fig.update_layout(**base_layout("Email Flow Between Departments", 420))
    return fig


def degree_dist_fig(G):
    degs = sorted([d for _, d in G.degree()], reverse=True)
    unique, counts = np.unique(degs, return_counts=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=unique, y=counts,
        marker=dict(
            color=np.log1p(counts),
            colorscale=[[0,"#161b27"],[0.4,"#c4831a"],[1,"#ffd166"]],
            showscale=False,
        ), name="Degree count",
    ))
    fig.update_layout(**base_layout("Degree Distribution  (Power-Law)", 300),
                      xaxis=dict(title="Degree", **AXIS_CFG),
                      yaxis=dict(title="Count",  **AXIS_CFG))
    return fig


def community_matrix_fig(G, node_meta, comm_map, dept_list):
    """Inter-community email volume as annotated heatmap."""
    n_comms = max(comm_map.values()) + 1 if comm_map else 1
    mat = np.zeros((n_comms, n_comms))
    for u, v, data in G.edges(data=True):
        cu = comm_map.get(u, 0); cv = comm_map.get(v, 0)
        mat[cu][cv] += data.get("weight", 1)

    comm_labels = [f"Cluster {i+1}" for i in range(n_comms)]
    fig = go.Figure(go.Heatmap(
        z=mat, x=comm_labels, y=comm_labels,
        colorscale=[[0,"#0e1117"],[0.4,"#c4831a"],[1,"#ffd166"]],
        text=np.round(mat).astype(int),
        texttemplate="%{text}",
        colorbar=dict(tickfont=dict(color="#e2e8f4"), title="Emails"),
    ))
    fig.update_layout(**base_layout("Inter-Community Communication Matrix", 380),
                      xaxis=dict(tickfont=dict(size=10)),
                      yaxis=dict(tickfont=dict(size=10), autorange="reversed"))
    return fig


def pagerank_bar(df_cent, top_n=15):
    top = df_cent.nlargest(top_n, "pagerank")
    fig = go.Figure(go.Bar(
        x=top["pagerank"], y=top["name"],
        orientation="h",
        marker=dict(
            color=top["pagerank"],
            colorscale=[[0,"#1c2334"],[0.5,"#c4831a"],[1,"#ffd166"]],
            showscale=False,
        ),
        text=[f'{v:.5f}' for v in top["pagerank"]],
        textposition="outside",
        customdata=top[["dept","role"]].values,
        hovertemplate="<b>%{y}</b><br>PageRank: %{x:.5f}<br>Dept: %{customdata[0]}<br>Role: %{customdata[1]}<extra></extra>",
    ))
    layout = base_layout(f"PageRank Influence Ranking — Top {top_n}", 400)
    layout["margin"] = dict(l=130, r=80, t=55, b=45)
    fig.update_layout(**layout,
                      xaxis=dict(title="PageRank", **AXIS_CFG),
                      yaxis=dict(autorange="reversed", tickfont=dict(size=10)))
    return fig


def timeseries_vol_fig(period_days, vol_mult, n_employees, seed=42):
    rng = np.random.default_rng(seed)
    days = np.arange(period_days)
    # Weekday cycle
    base_vol = n_employees * vol_mult * 3
    weekly   = np.array([1.0, 1.05, 1.08, 1.06, 0.95, 0.4, 0.25] * (period_days // 7 + 1))[:period_days]
    trend    = 1 + 0.003 * days
    noise    = rng.normal(1, 0.12, period_days)
    vol      = base_vol * weekly * trend * noise

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=days, y=vol, mode="lines",
        line=dict(color="#f5a623", width=2),
        fill="tozeroy", fillcolor="rgba(245,166,35,0.08)",
        name="Email Volume",
    ))
    # 7-day rolling avg
    if period_days >= 7:
        roll = pd.Series(vol).rolling(7, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=days, y=roll, mode="lines",
            line=dict(color="#ffd166", width=1.5, dash="dash"),
            name="7-day Average",
        ))
    fig.update_layout(**base_layout("Daily Email Volume Over Time", 340),
                      xaxis=dict(title="Day", **AXIS_CFG),
                      yaxis=dict(title="Emails Sent", **AXIS_CFG))
    return fig


def intervention_impact_fig(G, node_meta, cent, target_node):
    """Show connectivity impact of removing a node."""
    G2 = G.copy()
    G2.remove_node(target_node)

    metrics_before = {
        "Edges":       G.number_of_edges(),
        "Avg Degree":  round(sum(d for _, d in G.degree()) / max(G.number_of_nodes(), 1), 2),
        "Density":     round(nx.density(G), 4),
        "Components":  nx.number_weakly_connected_components(G),
    }
    metrics_after = {
        "Edges":       G2.number_of_edges(),
        "Avg Degree":  round(sum(d for _, d in G2.degree()) / max(G2.number_of_nodes(), 1), 2),
        "Density":     round(nx.density(G2), 4),
        "Components":  nx.number_weakly_connected_components(G2),
    }

    cats  = list(metrics_before.keys())
    norm_b = [metrics_before[c] / max(metrics_before[c], metrics_after[c], 1e-9) for c in cats]
    norm_a = [metrics_after[c]  / max(metrics_before[c], metrics_after[c], 1e-9) for c in cats]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Before Removal", x=cats, y=list(metrics_before.values()),
                          marker_color="#f5a623", opacity=0.85))
    fig.add_trace(go.Bar(name="After Removal",  x=cats, y=list(metrics_after.values()),
                          marker_color="#fb7185", opacity=0.85))
    fig.update_layout(**base_layout(f"Impact of Removing: {node_meta.get(target_node,{}).get('name','?')}", 360),
                      barmode="group",
                      xaxis=dict(**AXIS_CFG),
                      yaxis=dict(title="Value", **AXIS_CFG))
    return fig, metrics_before, metrics_after


# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Playfair Display',serif;font-size:1.3rem;font-weight:800;
                color:#f5a623;margin-bottom:0.2rem;">⚙ Configuration</div>
    <div style="font-size:0.73rem;color:#6b7a99;margin-bottom:1.2rem;
                font-family:'IBM Plex Mono',monospace;">
    Corporate Network Parameters</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-label">🏢 Network Scale</div>', unsafe_allow_html=True)
    n_employees = st.slider("Employees (N)", 100, 2000, 300, 50)
    n_levels    = st.slider("Hierarchy Levels", 3, 7, 4)

    st.markdown('<div class="sb-label">📨 Communication</div>', unsafe_allow_html=True)
    email_vol   = st.selectbox("Email Volume", ["Low", "Medium", "High"], index=1)
    time_period = st.selectbox("Time Period", ["Week", "Month", "Quarter"], index=1)

    st.markdown('<div class="sb-label">🔍 Filters</div>', unsafe_allow_html=True)
    dept_filter = st.multiselect("Department", DEPARTMENTS,
                                 default=[], placeholder="All departments")
    role_filter = st.multiselect("Role Level", ROLES,
                                 default=[], placeholder="All roles")

    st.divider()
    run_btn = st.button("▶  ANALYZE NETWORK", use_container_width=True)
    st.markdown("""
    <div style="margin-top:1rem;font-size:0.7rem;color:#6b7a99;
                font-family:'IBM Plex Mono',monospace;line-height:1.7;">
    📐 Model: Directed weighted graph<br>
    🏗 Topology: Hierarchical + BA random<br>
    ⚡ Cache: @st.cache_data enabled<br>
    📊 Centrality: 6 measures
    </div>""", unsafe_allow_html=True)


# ─── HERO ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-sub">📊 Graph Intelligence · Corporate Networks · Centrality Analysis</div>
  <div class="hero-title">Corporate Email Network <span>Analyzer</span> 📧</div>
  <p class="hero-desc" style="margin-top:0.6rem;">
    Graph modeling + centrality measures to detect <b style="color:#f5a623;">influencers</b>,
    <b style="color:#fb7185;">bottlenecks</b>, and <b style="color:#2dd4bf;">communication silos</b>
    across your organization. Analyze Communication Patterns &amp; Key Communicators.
  </p>
  <div>
    <span class="badge">Directed Graph</span>
    <span class="badge">6 Centrality Measures</span>
    <span class="badge">Community Detection</span>
    <span class="badge">PageRank</span>
    <span class="badge">What-If Analysis</span>
    <span class="badge">Sankey Flow</span>
  </div>
</div>
""", unsafe_allow_html=True)

# Legend
leg_html = "".join(
    f'<span class="lp"><span class="ld" style="background:{DEPT_COLORS[d]};"></span>{d}</span>'
    for d in DEPT_COLORS
)
st.markdown(f'<div style="margin-bottom:1rem;">{leg_html}</div>', unsafe_allow_html=True)


# ─── SESSION STATE ────────────────────────────────────────────────────────────
if "ready" not in st.session_state:
    st.session_state.ready = False

if run_btn:
    vol_mult    = VOL_MAP[email_vol]
    period_days = PERIOD_DAYS[time_period]

    with st.spinner("🔄 Building corporate network & computing centralities..."):
        G, node_meta, dept_list, cent, df_cent, comms, comm_map = detect_communities(
            n_employees, n_levels, vol_mult, period_days, seed=42
        )

    # Apply filters
    df_display = df_cent.copy()
    if dept_filter:
        df_display = df_display[df_display["dept"].isin(dept_filter)]
    if role_filter:
        df_display = df_display[df_display["role"].isin(role_filter)]

    st.session_state.update({
        "ready": True, "G": G, "node_meta": node_meta,
        "dept_list": dept_list, "cent": cent,
        "df_cent": df_cent, "df_display": df_display,
        "comms": comms, "comm_map": comm_map,
        "n_employees": n_employees, "n_levels": n_levels,
        "vol_mult": vol_mult, "period_days": period_days,
        "email_vol": email_vol, "time_period": time_period,
    })
    st.success(f"✅ Network ready — {G.number_of_nodes():,} nodes · {G.number_of_edges():,} edges · {len(comms)} communities detected")


# ─── TABS ────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "🌐  Network Overview",
    "📐  Centrality Analysis",
    "🌟  Key Communicators",
    "🔵  Community Detection",
    "📈  Communication Flow",
    "🔧  Interventions",
])
tab_ov, tab_cent, tab_key, tab_comm, tab_flow, tab_int = tabs

_PLACEHOLDER = """
<div style="text-align:center;padding:4rem 2rem;">
  <div style="font-size:2.5rem;margin-bottom:0.8rem;">📧</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:1rem;
              color:#f5a623;margin-bottom:0.4rem;">Ready to Analyze</div>
  <div style="color:#6b7a99;font-size:0.88rem;">
    Configure parameters in the sidebar, then click
    <b style="color:#f5a623;">▶ ANALYZE NETWORK</b>
  </div>
</div>"""


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — NETWORK OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
with tab_ov:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        G        = st.session_state.G
        node_meta = st.session_state.node_meta
        dept_list = st.session_state.dept_list
        cent      = st.session_state.cent
        df_cent   = st.session_state.df_cent

        # ── KPIs ──
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        n_nodes  = G.number_of_nodes()
        n_edges  = G.number_of_edges()
        avg_deg  = round(sum(d for _, d in G.degree()) / max(n_nodes, 1), 2)
        density  = round(nx.density(G), 5)
        try:
            Gu     = G.to_undirected()
            lcc    = max(nx.connected_components(Gu), key=len)
            diam   = nx.diameter(Gu.subgraph(lcc)) if len(lcc) < 300 else "N/A"
        except Exception:
            diam   = "N/A"
        recip = round(nx.overall_reciprocity(G), 3)

        for col, label, val, color, sub in [
            (c1, "EMPLOYEES",    f"{n_nodes:,}",   "amber",  "nodes"),
            (c2, "EMAILS (EDGES)", f"{n_edges:,}", "gold",   "directed edges"),
            (c3, "AVG DEGREE",   str(avg_deg),     "teal",   "connections/node"),
            (c4, "DENSITY",      str(density),     "sky",    "graph density"),
            (c5, "DIAMETER",     str(diam),        "violet", "max shortest path"),
            (c6, "RECIPROCITY",  str(recip),       "rose",   "reply rate"),
        ]:
            with col:
                st.markdown(f"""
                <div class="kpi {color}">
                  <div class="kpi-top"></div>
                  <div class="kpi-label">{label}</div>
                  <div class="kpi-val">{val}</div>
                  <div class="kpi-sub">{sub}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Network graph ──
        st.markdown('<div class="sec-hdr">🌐 Force-Directed Network Graph</div>', unsafe_allow_html=True)
        max_vis = 300 if n_nodes > 800 else (500 if n_nodes > 400 else n_nodes)
        fig_net = network_graph_fig(G, node_meta, dept_list, cent, layout_nodes=max_vis, seed=42)
        st.plotly_chart(fig_net, use_container_width=True)

        if n_nodes > max_vis:
            st.markdown(f"""<div class="insight">
            ℹ️ Showing a representative sample of <b>{max_vis}</b> nodes from {n_nodes:,} total
            (top-degree hubs + random sample). Full centrality analysis covers all nodes.
            </div>""", unsafe_allow_html=True)

        # ── Degree dist ──
        col_l, col_r = st.columns([3, 2])
        with col_l:
            st.plotly_chart(degree_dist_fig(G), use_container_width=True)
        with col_r:
            # Dept email volume table
            dept_vol = defaultdict(int)
            for u, v, d in G.edges(data=True):
                dept_vol[node_meta.get(u, {}).get("dept", "?")] += d.get("weight", 1)
            df_dv = pd.DataFrame([
                {"Department": k, "Total Emails": v,
                 "% Share": round(100 * v / max(sum(dept_vol.values()), 1), 1)}
                for k, v in sorted(dept_vol.items(), key=lambda x: -x[1])
            ])
            st.markdown('<div class="sec-hdr" style="margin-top:0.5rem;">📊 Email Volume by Dept</div>',
                        unsafe_allow_html=True)
            st.dataframe(df_dv, use_container_width=True, hide_index=True, height=260)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CENTRALITY ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tab_cent:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        df_cent   = st.session_state.df_cent
        df_display = st.session_state.df_display

        top_n = st.slider("Show top N nodes", 10, 50, 20, 5)

        # ── Table ──
        st.markdown('<div class="sec-hdr">📋 Centrality Scores — Top Nodes</div>', unsafe_allow_html=True)
        df_table = centrality_table(df_display if len(df_display) > 0 else df_cent, top_n)
        fmt_cols = ["degree","in_degree","out_degree","betweenness","closeness","eigenvector","pagerank"]
        st.dataframe(
            df_table.style
            .bar(subset=["degree"],      color="#c4831a", vmin=0)
            .bar(subset=["betweenness"], color="#fb7185", vmin=0)
            .bar(subset=["pagerank"],    color="#2dd4bf", vmin=0)
            .format({c: "{:.4f}" for c in fmt_cols}),
            use_container_width=True, hide_index=True, height=380,
        )

        st.markdown("<br>", unsafe_allow_html=True)
        col_l, col_r = st.columns(2)

        # ── Radar chart ──
        with col_l:
            st.markdown('<div class="sec-hdr">🕸 Centrality Radar — Top 5</div>', unsafe_allow_html=True)
            top5 = df_cent.nlargest(5, "degree")
            cent_cols = ["degree", "in_degree", "out_degree", "betweenness", "closeness"]
            st.plotly_chart(radar_chart(df_cent, top5, cent_cols), use_container_width=True)

        # ── Correlation heatmap ──
        with col_r:
            st.markdown('<div class="sec-hdr">🔥 Centrality Correlation</div>', unsafe_allow_html=True)
            corr_cols = ["degree", "betweenness", "closeness", "eigenvector", "pagerank"]
            st.plotly_chart(centrality_heatmap(df_cent, corr_cols), use_container_width=True)

        st.markdown("""<div class="insight">
        📐 <b>Betweenness centrality</b> identifies gatekeepers — employees who lie on many 
        shortest paths. High betweenness + low degree = information bottleneck risk. 
        High PageRank indicates sustained influence propagation beyond direct connections.
        </div>""", unsafe_allow_html=True)

        # ── In vs Out scatter ──
        st.markdown('<div class="sec-hdr">📤 In-Degree vs Out-Degree (Sender/Receiver Profile)</div>',
                    unsafe_allow_html=True)
        fig_io = go.Figure()
        for dept in st.session_state.dept_list:
            sub = df_cent[df_cent["dept"] == dept]
            fig_io.add_trace(go.Scatter(
                x=sub["in_degree"], y=sub["out_degree"],
                mode="markers",
                marker=dict(size=6, color=DEPT_COLORS.get(dept, "#888"), opacity=0.75,
                            line=dict(width=0.3, color="rgba(0,0,0,0.5)")),
                name=dept,
                text=sub["name"] + "<br>" + sub["role"],
                hoverinfo="text+x+y",
            ))
        # Diagonal
        mx = df_cent[["in_degree","out_degree"]].max().max()
        fig_io.add_trace(go.Scatter(x=[0, mx], y=[0, mx], mode="lines",
                                     line=dict(color="rgba(245,166,35,0.3)", dash="dash", width=1),
                                     showlegend=False, name="Balanced"))
        fig_io.update_layout(**base_layout("In-Degree vs Out-Degree by Department", 380),
                              xaxis=dict(title="In-Degree (Emails Received)", **AXIS_CFG),
                              yaxis=dict(title="Out-Degree (Emails Sent)", **AXIS_CFG))
        st.plotly_chart(fig_io, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — KEY COMMUNICATORS
# ══════════════════════════════════════════════════════════════════════════════
with tab_key:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        G        = st.session_state.G
        node_meta = st.session_state.node_meta
        dept_list = st.session_state.dept_list
        cent      = st.session_state.cent
        df_cent   = st.session_state.df_cent

        # ── st.metric KPIs ──
        st.markdown('<div class="sec-hdr">🌟 Key Communicator Scores</div>', unsafe_allow_html=True)

        top_pr   = df_cent.nlargest(1, "pagerank").iloc[0]
        top_bet  = df_cent.nlargest(1, "betweenness").iloc[0]
        top_out  = df_cent.nlargest(1, "out_degree").iloc[0]
        top_in   = df_cent.nlargest(1, "in_degree").iloc[0]
        top_close = df_cent.nlargest(1, "closeness").iloc[0]
        top_eigen = df_cent.nlargest(1, "eigenvector").iloc[0]

        m1, m2, m3, m4, m5, m6 = st.columns(6)
        with m1: st.metric("🏆 Influencer (PageRank)",  top_pr["name"],   f"PR={top_pr['pagerank']:.5f}")
        with m2: st.metric("🚦 Gatekeeper (Betweenn.)", top_bet["name"],  f"BC={top_bet['betweenness']:.4f}")
        with m3: st.metric("📤 Top Sender",              top_out["name"],  f"Out={top_out['out_degree']:.4f}")
        with m4: st.metric("📥 Top Receiver",            top_in["name"],   f"In={top_in['in_degree']:.4f}")
        with m5: st.metric("⚡ Most Reachable",          top_close["name"],f"CC={top_close['closeness']:.4f}")
        with m6: st.metric("🕸 Network Hub",             top_eigen["name"],f"EC={top_eigen['eigenvector']:.4f}")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Sankey ──
        st.markdown('<div class="sec-hdr">📊 Email Flow — Department Sankey Diagram</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(sankey_dept_flow(G, node_meta, dept_list), use_container_width=True)

        # ── Bottleneck table ──
        st.markdown('<div class="sec-hdr">🚨 Bottleneck Nodes (High Betweenness)</div>',
                    unsafe_allow_html=True)
        threshold_pct = st.slider("Betweenness threshold percentile", 80, 99, 90)
        thresh = np.percentile(df_cent["betweenness"], threshold_pct)
        df_bot = df_cent[df_cent["betweenness"] >= thresh][
            ["name", "dept", "role", "betweenness", "degree", "pagerank"]
        ].sort_values("betweenness", ascending=False).head(20)

        st.dataframe(
            df_bot.style
            .bar(subset=["betweenness"], color="#fb7185", vmin=0)
            .format({"betweenness": "{:.4f}", "degree": "{:.4f}", "pagerank": "{:.6f}"}),
            use_container_width=True, hide_index=True,
        )

        st.markdown(f"""<div class="warn-box">
        ⚠️ <b>{len(df_bot)} bottleneck nodes</b> detected (top {100 - threshold_pct}% by betweenness).
        These employees control information flow — their absence or overwhelm creates
        communication silos. Consider cross-training or distributing their responsibilities.
        </div>""", unsafe_allow_html=True)

        # ── PageRank bar ──
        st.markdown("<br>", unsafe_allow_html=True)
        st.plotly_chart(pagerank_bar(df_cent, top_n=15), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — COMMUNITY DETECTION
# ══════════════════════════════════════════════════════════════════════════════
with tab_comm:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        G        = st.session_state.G
        node_meta = st.session_state.node_meta
        dept_list = st.session_state.dept_list
        comms     = st.session_state.comms
        comm_map  = st.session_state.comm_map
        df_cent   = st.session_state.df_cent

        n_comms = len(comms)
        sizes   = sorted([len(c) for c in comms], reverse=True)

        # ── KPIs ──
        c1, c2, c3, c4 = st.columns(4)
        with c1: st.markdown(f"""<div class="kpi amber"><div class="kpi-top"></div>
            <div class="kpi-label">Communities</div>
            <div class="kpi-val">{n_comms}</div>
            <div class="kpi-sub">Louvain clusters</div></div>""", unsafe_allow_html=True)
        with c2: st.markdown(f"""<div class="kpi teal"><div class="kpi-top"></div>
            <div class="kpi-label">Largest Cluster</div>
            <div class="kpi-val">{sizes[0] if sizes else 0}</div>
            <div class="kpi-sub">nodes</div></div>""", unsafe_allow_html=True)
        with c3: st.markdown(f"""<div class="kpi sky"><div class="kpi-top"></div>
            <div class="kpi-label">Smallest Cluster</div>
            <div class="kpi-val">{sizes[-1] if sizes else 0}</div>
            <div class="kpi-sub">nodes</div></div>""", unsafe_allow_html=True)
        with c4:
            # Modularity estimate (intra / total)
            intra = sum(G[u][v].get("weight",1) for u,v in G.edges()
                        if comm_map.get(u,0)==comm_map.get(v,0))
            total = sum(d.get("weight",1) for _,_,d in G.edges(data=True))
            mod   = round(intra / max(total, 1), 3)
            st.markdown(f"""<div class="kpi violet"><div class="kpi-top"></div>
                <div class="kpi-label">Intra-Comm Share</div>
                <div class="kpi-val">{mod}</div>
                <div class="kpi-sub">of total email volume</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Community size bar ──
        col_l, col_r = st.columns([3, 2])
        with col_l:
            st.markdown('<div class="sec-hdr">🔵 Community Sizes</div>', unsafe_allow_html=True)
            fig_cs = go.Figure(go.Bar(
                x=[f"C{i+1}" for i in range(n_comms)],
                y=sizes,
                marker=dict(
                    color=sizes,
                    colorscale=[[0,"#1c2334"],[0.5,"#c4831a"],[1,"#ffd166"]],
                    showscale=False,
                ),
                text=sizes, textposition="outside",
            ))
            fig_cs.update_layout(**base_layout("Community Size Distribution", 300),
                                  xaxis=dict(**AXIS_CFG), yaxis=dict(title="Members", **AXIS_CFG))
            st.plotly_chart(fig_cs, use_container_width=True)

        with col_r:
            # Community dept composition for top 5 communities
            st.markdown('<div class="sec-hdr">🏢 Top Cluster Composition</div>', unsafe_allow_html=True)
            rows = []
            for i, c in enumerate(comms[:5]):
                dept_count = defaultdict(int)
                for n in c:
                    dept_count[node_meta.get(n,{}).get("dept","?")] += 1
                dom_dept = max(dept_count, key=dept_count.get) if dept_count else "?"
                rows.append({
                    "Cluster": f"C{i+1}", "Size": len(c),
                    "Dominant Dept": dom_dept,
                    "Dept Share %": round(100*dept_count[dom_dept]/max(len(c),1), 1),
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True, height=220)

        # ── Inter-community matrix ──
        st.markdown('<div class="sec-hdr">🔗 Inter-Community Communication Matrix</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(community_matrix_fig(G, node_meta, comm_map, dept_list),
                        use_container_width=True)

        # ── Silo detection ──
        st.markdown('<div class="sec-hdr">🚧 Silo Detection</div>', unsafe_allow_html=True)
        silo_rows = []
        for i, comm in enumerate(comms):
            if len(comm) < 3:
                continue
            inter_edges = sum(1 for n in comm for nb in G.neighbors(n) if comm_map.get(nb,-1) != i)
            total_edges = sum(1 for n in comm for _ in G.neighbors(n))
            inter_ratio = inter_edges / max(total_edges, 1)
            silo_rows.append({
                "Cluster":   f"C{i+1}",
                "Size":      len(comm),
                "Inter-Comm Ratio": round(inter_ratio, 3),
                "Status": "🔴 SILO" if inter_ratio < 0.15 else
                          "🟡 SEMI-ISOLATED" if inter_ratio < 0.30 else "🟢 CONNECTED",
            })
        df_silo = pd.DataFrame(silo_rows).sort_values("Inter-Comm Ratio")
        st.dataframe(df_silo, use_container_width=True, hide_index=True)

        silos = [r for r in silo_rows if "SILO" in r["Status"]]
        if silos:
            st.markdown(f"""<div class="warn-box">
            🚧 <b>{len(silos)} isolated cluster(s)</b> detected with &lt;15% inter-community 
            communication. These silos limit knowledge sharing and innovation.
            Consider cross-functional projects or leadership bridges.
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""<div class="success-box">
            ✅ No severe silos detected. All communities maintain adequate inter-community 
            communication (>15% of emails cross cluster boundaries).
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — COMMUNICATION FLOW
# ══════════════════════════════════════════════════════════════════════════════
with tab_flow:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        G          = st.session_state.G
        node_meta  = st.session_state.node_meta
        dept_list  = st.session_state.dept_list
        df_cent    = st.session_state.df_cent
        vol_mult   = st.session_state.vol_mult
        period_days = st.session_state.period_days

        # ── Time-series volume ──
        st.markdown('<div class="sec-hdr">📈 Daily Email Volume</div>', unsafe_allow_html=True)
        st.plotly_chart(
            timeseries_vol_fig(period_days, vol_mult, G.number_of_nodes(), seed=42),
            use_container_width=True,
        )

        col_l, col_r = st.columns(2)

        # ── PageRank bar ──
        with col_l:
            st.plotly_chart(pagerank_bar(df_cent, top_n=12), use_container_width=True)

        # ── Dept-level time series ──
        with col_r:
            st.markdown('<div class="sec-hdr">🏢 Email Volume by Department (Simulated)</div>',
                        unsafe_allow_html=True)
            rng2 = np.random.default_rng(99)
            days = np.arange(period_days)
            fig_dept_ts = go.Figure()
            for dept in dept_list:
                base = rng2.uniform(0.8, 1.5)
                weekly = np.array([1.0,1.05,1.08,1.06,0.9,0.35,0.2]*(period_days//7+1))[:period_days]
                vol = base * weekly * rng2.normal(100, 12, period_days) * vol_mult
                fig_dept_ts.add_trace(go.Scatter(
                    x=days, y=vol, mode="lines", name=dept,
                    line=dict(color=DEPT_COLORS.get(dept,"#888"), width=1.8),
                ))
            fig_dept_ts.update_layout(
                **base_layout("Per-Department Email Volume", 360),
                xaxis=dict(title="Day", **AXIS_CFG),
                yaxis=dict(title="Emails", **AXIS_CFG),
            )
            st.plotly_chart(fig_dept_ts, use_container_width=True)

        # ── Role level heatmap ──
        st.markdown('<div class="sec-hdr">🔥 Role-to-Role Email Heatmap</div>', unsafe_allow_html=True)
        roles_present = df_cent["role"].unique().tolist()
        role_mat = pd.DataFrame(0.0, index=roles_present, columns=roles_present)
        for u, v, d in G.edges(data=True):
            ru = node_meta.get(u, {}).get("role")
            rv = node_meta.get(v, {}).get("role")
            if ru in role_mat.index and rv in role_mat.columns:
                role_mat.loc[ru, rv] += d.get("weight", 1)
        fig_role_hm = go.Figure(go.Heatmap(
            z=role_mat.values, x=role_mat.columns.tolist(), y=role_mat.index.tolist(),
            colorscale=[[0,"#0e1117"],[0.4,"#c4831a"],[1,"#ffd166"]],
            text=np.round(role_mat.values).astype(int),
            texttemplate="%{text}",
            colorbar=dict(tickfont=dict(color="#e2e8f4"), title="Emails"),
        ))
        fig_role_hm.update_layout(
            **base_layout("Email Volume: Role → Role (Total Weight)", 340),
            xaxis=dict(title="To Role", tickfont=dict(size=10)),
            yaxis=dict(title="From Role", tickfont=dict(size=10), autorange="reversed"),
        )
        st.plotly_chart(fig_role_hm, use_container_width=True)

        st.markdown("""<div class="insight">
        📌 <b>Top-down vs bottom-up flow:</b> Healthy organizations show balanced 
        upward and downward email flows. Skewed out-degree ratios in senior roles may 
        indicate over-reliance on cascade communication rather than collaborative dialogue.
        Inspired by Enron email network research [Klimt & Yang, 2004; Diesner et al., 2005].
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 — INTERVENTIONS
# ══════════════════════════════════════════════════════════════════════════════
with tab_int:
    if not st.session_state.ready:
        st.markdown(_PLACEHOLDER, unsafe_allow_html=True)
    else:
        G         = st.session_state.G
        node_meta = st.session_state.node_meta
        cent      = st.session_state.cent
        df_cent   = st.session_state.df_cent

        st.markdown("""<div class="insight">
        🔧 <b>What-If Analysis:</b> Simulate the removal of a key employee and observe 
        the structural impact on network connectivity, average degree, and density.
        This models employee attrition, restructuring, or role elimination.
        </div>""", unsafe_allow_html=True)

        # Select target node
        st.markdown('<div class="sec-hdr">🎯 Select Target Employee</div>', unsafe_allow_html=True)

        col_sel1, col_sel2 = st.columns([2, 1])
        with col_sel1:
            strategy = st.radio(
                "Selection strategy",
                ["Top by PageRank", "Top by Betweenness", "Top by Degree", "Custom node ID"],
                horizontal=True,
            )
        with col_sel2:
            custom_id = st.number_input("Custom Node ID", 0, G.number_of_nodes()-1, 0,
                                         disabled=(strategy != "Custom node ID"))

        if strategy == "Top by PageRank":
            target_node = int(df_cent.nlargest(1, "pagerank")["node_id"].iloc[0])
        elif strategy == "Top by Betweenness":
            target_node = int(df_cent.nlargest(1, "betweenness")["node_id"].iloc[0])
        elif strategy == "Top by Degree":
            target_node = int(df_cent.nlargest(1, "degree")["node_id"].iloc[0])
        else:
            target_node = int(custom_id)

        # Show target info
        target_info = node_meta.get(target_node, {})
        ti1, ti2, ti3, ti4 = st.columns(4)
        with ti1: st.markdown(f"""<div class="kpi amber"><div class="kpi-top"></div>
            <div class="kpi-label">Employee</div>
            <div class="kpi-val" style="font-size:1.1rem;">{target_info.get('name','?')}</div>
            <div class="kpi-sub">target node</div></div>""", unsafe_allow_html=True)
        with ti2: st.markdown(f"""<div class="kpi sky"><div class="kpi-top"></div>
            <div class="kpi-label">Department</div>
            <div class="kpi-val" style="font-size:1.1rem;">{target_info.get('dept','?')}</div>
            <div class="kpi-sub">org unit</div></div>""", unsafe_allow_html=True)
        with ti3: st.markdown(f"""<div class="kpi violet"><div class="kpi-top"></div>
            <div class="kpi-label">Role</div>
            <div class="kpi-val" style="font-size:1.1rem;">{target_info.get('role','?')}</div>
            <div class="kpi-sub">hierarchy level</div></div>""", unsafe_allow_html=True)
        with ti4: st.markdown(f"""<div class="kpi rose"><div class="kpi-top"></div>
            <div class="kpi-label">Direct Connections</div>
            <div class="kpi-val">{G.degree(target_node)}</div>
            <div class="kpi-sub">edges (in+out)</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Impact plot ──
        st.markdown('<div class="sec-hdr">📉 Structural Impact Analysis</div>', unsafe_allow_html=True)
        fig_imp, mb, ma = intervention_impact_fig(G, node_meta, cent, target_node)
        st.plotly_chart(fig_imp, use_container_width=True)

        # Delta table
        delta_rows = []
        for metric in mb:
            before = mb[metric]; after = ma[metric]
            if isinstance(before, (int, float)):
                chg    = round(after - before, 4)
                pct    = round(100 * chg / max(abs(before), 1e-9), 2)
                status = "🟢 Improved" if (metric != "Components" and chg >= 0) or \
                         (metric == "Components" and chg <= 0) else "🔴 Degraded"
                delta_rows.append({
                    "Metric":  metric,
                    "Before":  before,
                    "After":   after,
                    "Change":  chg,
                    "% Change": f"{pct:+.2f}%",
                    "Status":  status,
                })
        st.dataframe(pd.DataFrame(delta_rows), use_container_width=True, hide_index=True)

        # ── Reorg suggestions ──
        st.markdown('<div class="sec-hdr">💡 Reorganization Recommendations</div>',
                    unsafe_allow_html=True)
        pr_score  = df_cent.loc[df_cent["node_id"]==target_node, "pagerank"].values
        bet_score = df_cent.loc[df_cent["node_id"]==target_node, "betweenness"].values
        pr_val    = pr_score[0] if len(pr_score) else 0
        bet_val   = bet_score[0] if len(bet_score) else 0

        pr_pct  = np.percentile(df_cent["pagerank"], 90)
        bet_pct = np.percentile(df_cent["betweenness"], 90)

        recs = []
        if pr_val >= pr_pct:
            recs.append("🏆 This is a **high-influence node** (top 10% PageRank). "
                        "Consider succession planning and knowledge documentation.")
        if bet_val >= bet_pct:
            recs.append("🚦 This node is a **gatekeeper** (top 10% betweenness). "
                        "Distribute its communication load across 2–3 peers to reduce bottleneck risk.")
        if ma["Components"] > mb["Components"]:
            recs.append(f"⚠️ Removing this node **fragments the network** into {ma['Components']} "
                        f"components (was {mb['Components']}). Critical succession risk.")
        if not recs:
            recs.append("✅ This node has **moderate centrality**. Removal has limited structural impact.")

        for r in recs:
            st.markdown(f"""<div class="insight">{r}</div>""", unsafe_allow_html=True)

        # ── Multi-node cascade removal ──
        with st.expander("🔁 Cascade Removal — Remove Top-N Nodes"):
            k = st.slider("Remove top K nodes by betweenness", 1, min(20, G.number_of_nodes()//10), 3)
            top_k_nodes = df_cent.nlargest(k, "betweenness")["node_id"].tolist()
            G_cascade = G.copy()
            G_cascade.remove_nodes_from(top_k_nodes)
            cc_after = nx.number_weakly_connected_components(G_cascade)
            density_after = round(nx.density(G_cascade), 6)
            edges_after = G_cascade.number_of_edges()

            r1, r2, r3 = st.columns(3)
            with r1: st.metric("Components After", cc_after, delta=cc_after - mb["Components"],
                                delta_color="inverse")
            with r2: st.metric("Edges Remaining", edges_after, delta=edges_after - G.number_of_edges())
            with r3: st.metric("New Density", density_after, delta=round(density_after - nx.density(G), 6))
            st.caption(f"Removed: {[node_meta.get(n,{}).get('name','?') for n in top_k_nodes[:5]]}{'...' if k>5 else ''}")


# ─── FOOTER ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  <div style="margin-bottom:0.45rem;">
    <span style="font-family:'Playfair Display',serif;font-size:1rem;
                 font-weight:800;color:#f5a623;">📧 Corporate Email Network Analyzer</span>
  </div>
  <div style="margin-bottom:0.35rem;">
    Corporate email networks follow power-law degree distributions —
    <a href="https://www.cs.cmu.edu/~enron/" target="_blank">Enron Email Dataset [Klimt & Yang, 2004]</a> ·
    <a href="https://dl.acm.org/doi/10.1145/1065385.1065430" target="_blank">Diesner et al., CIKM 2005</a> ·
    <a href="https://epubs.siam.org/doi/10.1137/S003614450342480" target="_blank">Pastor-Satorras & Vespignani, SIAM 2004</a>
  </div>
  <div style="color:#3d4f6b;">
    Built with Streamlit · NetworkX · Plotly · Pandas · NumPy
    &nbsp;|&nbsp; Model: Directed weighted hierarchical graph + Louvain community detection
  </div>
</div>
""", unsafe_allow_html=True)