import streamlit as st
import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import random
import math
import warnings
warnings.filterwarnings('ignore')

DEPARTMENTS = ['HR', 'Finance', 'IT', 'Marketing', 'Sales']
COLORS = {'HR': '#00e5ff', 'Finance': '#ff3366', 'IT': '#00ff88', 'Marketing': '#b44fff', 'Sales': '#ff8c00'}

@st.cache_data
def build_email_network(N, m, seed=42):
    G = nx.barabasi_albert_graph(N, m, seed=seed).to_directed()
    return G

@st.cache_data
def assign_departments(G, seed=42):
    rng = np.random.default_rng(seed)
    dept_map = {}
    nodes = list(G.nodes())
    for n in nodes:
        dept_map[n] = rng.choice(DEPARTMENTS)
    return dept_map

@st.cache_data
def assign_email_weights(G, low_w, high_w, seed=42):
    rng = np.random.default_rng(seed)
    for u, v in G.edges():
        G[u][v]['weight'] = int(rng.integers(low_w, high_w + 1))
    return G

@st.cache_data
def compute_metrics(N, m, low_w, high_w, seed=42):
    G = build_email_network(N, m, seed)
    dept_map = assign_departments(G, seed)
    G = assign_email_weights(G, low_w, high_w, seed)

    deg = dict(G.degree())
    indeg = dict(G.in_degree())
    outdeg = dict(G.out_degree())
    bet = nx.betweenness_centrality(G, normalized=True)
    pr = nx.pagerank(G, weight='weight')

    df = pd.DataFrame({
        'Employee': list(G.nodes()),
        'Department': [dept_map[n] for n in G.nodes()],
        'Degree': [deg[n] for n in G.nodes()],
        'In-Degree': [indeg[n] for n in G.nodes()],
        'Out-Degree': [outdeg[n] for n in G.nodes()],
        'Betweenness': [bet[n] for n in G.nodes()],
        'PageRank': [pr[n] for n in G.nodes()]
    })

    return G, dept_map, df

def make_network_fig(G, dept_map):
    pos = nx.spring_layout(G, seed=42)

    edge_x = []
    edge_y = []
    for u, v in G.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        mode='lines',
        hoverinfo='none'
    )

    node_traces = []
    for dept in DEPARTMENTS:
        x_n, y_n, txt = [], [], []
        for node in G.nodes():
            if dept_map[node] == dept:
                x_n.append(pos[node][0])
                y_n.append(pos[node][1])
                txt.append(f"Employee {node}<br>Department: {dept}")
        if x_n:
            node_traces.append(go.Scatter(
                x=x_n, y=y_n,
                mode='markers',
                marker=dict(size=9, color=COLORS[dept]),
                name=dept,
                text=txt,
                hoverinfo='text'
            ))

    fig = go.Figure(data=[edge_trace] + node_traces)
    fig.update_layout(
        title="Corporate Email Network",
        showlegend=True,
        xaxis_showgrid=False,
        yaxis_showgrid=False,
        height=500
    )
    return fig

def make_bar_fig(df):
    top_df = df.sort_values('PageRank', ascending=False).head(10)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=top_df['Employee'].astype(str),
        y=top_df['PageRank'],
        name='PageRank'
    ))

    fig.update_layout(
        title="Top 10 Key Communicators (PageRank)",
        xaxis_title="Employee ID",
        yaxis_title="PageRank Score",
        height=400
    )
    return fig

def make_department_fig(df):
    dept_counts = df['Department'].value_counts().reset_index()
    dept_counts.columns = ['Department', 'Employees']

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=dept_counts['Department'],
        y=dept_counts['Employees'],
        name='Employees'
    ))

    fig.update_layout(
        title="Employees by Department",
        xaxis_title="Department",
        yaxis_title="Count",
        height=400
    )
    return fig

st.title("Corporate Email Network Modelling")
st.write("Analyze employee communication patterns using Graph Modelling + Centrality Measures")

with st.sidebar:
    col1, col2 = st.columns(2)
    with col1:
        N = st.slider("Employees", 50, 300, 150)
        m = st.slider("Connections", 2, 8, 3)
    with col2:
        low_w = st.slider("Min Emails", 1, 5, 1)
        high_w = st.slider("Max Emails", 5, 25, 10)

if st.button("Analyze Network"):
    with st.spinner("Running..."):
        G, dept_map, df = compute_metrics(N, m, low_w, high_w)

        total_emails = sum(nx.get_edge_attributes(G, 'weight').values())
        density = nx.density(G)
        avg_degree = np.mean(list(dict(G.degree()).values()))
        top_emp = df.sort_values('PageRank', ascending=False).iloc[0]['Employee']

        st.session_state.update(
            G=G,
            dept_map=dept_map,
            df=df,
            total_emails=total_emails,
            density=density,
            avg_degree=avg_degree,
            top_emp=top_emp
        )
        st.success("Done!")

if 'df' in st.session_state:
    tab1, tab2, tab3 = st.tabs(["Network", "Results", "Key Communicators"])

    with tab1:
        fig = make_network_fig(st.session_state['G'], st.session_state['dept_map'])
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Employees", st.session_state['G'].number_of_nodes())
        col2.metric("Emails", st.session_state['total_emails'])
        col3.metric("Density", f"{st.session_state['density']:.4f}")
        col4.metric("Avg Degree", f"{st.session_state['avg_degree']:.2f}")

        st.dataframe(
            st.session_state['df'].sort_values('PageRank', ascending=False).reset_index(drop=True),
            use_container_width=True
        )

        fig2 = make_department_fig(st.session_state['df'])
        st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        st.subheader("Top Employee Communicators")
        fig3 = make_bar_fig(st.session_state['df'])
        st.plotly_chart(fig3, use_container_width=True)

        top_df = st.session_state['df'].sort_values('PageRank', ascending=False).head(10)
        st.dataframe(top_df.reset_index(drop=True), use_container_width=True)
