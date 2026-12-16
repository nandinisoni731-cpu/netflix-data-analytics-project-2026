
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Netflix | Analytics Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #101010;
    color: #FFFFFF;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: #191919;
    border-right: 1px solid #303030;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #E50914;
}

h1, h2, h3 {
    color: white;
}

p, label {
    color: #BBBBBB;
}

.hero {
    background: linear-gradient(110deg, #290609, #171717 65%, #101010);
    border: 1px solid #4b171a;
    border-radius: 18px;
    padding: 38px;
    margin-bottom: 30px;
}

.hero h1 {
    font-size: 42px;
    font-weight: 850;
    margin: 0;
    color: white;
}

.hero span {
    color: #E50914;
}

.hero p {
    font-size: 15px;
    color: #CCCCCC;
    margin-top: 12px;
}

.kpi {
    background: linear-gradient(145deg, #252525, #191919);
    border: 1px solid #383838;
    border-radius: 14px;
    padding: 23px;
    min-height: 125px;
}

.kpi-label {
    color: #AAAAAA;
    font-size: 13px;
    font-weight: 600;
}

.kpi-value {
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-top: 12px;
}

.kpi-accent {
    color: #E50914;
}

.section-title {
    font-size: 22px;
    font-weight: 750;
    margin-top: 28px;
    margin-bottom: 15px;
    color: white;
}

.chart-card {
    background: #191919;
    border: 1px solid #303030;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 18px;
}

div[data-testid="stMetric"] {
    background: #202020;
    border: 1px solid #383838;
    padding: 18px;
    border-radius: 12px;
}

.stButton button {
    background: #E50914;
    color: white;
    border: none;
    border-radius: 8px;
}

hr {
    border-color: #333333;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():
    data = pd.read_csv("data/netflix_cleaned.csv")

    data["date_added"] = pd.to_datetime(
        data["date_added"], errors="coerce"
    )

    return data


df = load_data()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("# 🎬 NETFLIX")
st.sidebar.caption("ANALYTICS STUDIO")
st.sidebar.divider()

st.sidebar.subheader("Explore Catalogue")

types = sorted(df["type"].dropna().unique())

selected_types = st.sidebar.multiselect(
    "Content Type",
    types,
    default=types
)

min_year = int(df["release_year"].min())
max_year = int(df["release_year"].max())

year_range = st.sidebar.slider(
    "Release Year",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

countries = sorted({
    country.strip()
    for value in df["country"].dropna()
    if value != "Unknown"
    for country in value.split(",")
})

selected_country = st.sidebar.selectbox(
    "Country",
    ["All Countries"] + countries
)

st.sidebar.divider()
st.sidebar.caption("NETFLIX DATA ANALYSIS PROJECT")


# ==========================================
# FILTER DATA
# ==========================================

filtered_df = df[
    (df["type"].isin(selected_types)) &
    (df["release_year"].between(
        year_range[0], year_range[1]
    ))
].copy()

if selected_country != "All Countries":
    filtered_df = filtered_df[
        filtered_df["country"].str.contains(
            selected_country,
            case=False,
            na=False,
            regex=False
        )
    ]


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <h1>NETFLIX <span>ANALYTICS</span></h1>
    <p>
        Explore the world of movies and television.
        Discover content trends, genres and global distribution.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# KPI CARDS
# ==========================================

total = len(filtered_df)

movies = (filtered_df["type"] == "Movie").sum()
shows = (filtered_df["type"] == "TV Show").sum()

country_total = (
    filtered_df[filtered_df["country"] != "Unknown"]["country"]
    .str.split(",")
    .explode()
    .str.strip()
    .nunique()
)

st.markdown('<div class="section-title">OVERVIEW</div>',
            unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)

metrics = [
    (c1, "TOTAL TITLES", f"{total:,}"),
    (c2, "MOVIES", f"{movies:,}"),
    (c3, "TV SHOWS", f"{shows:,}"),
    (c4, "COUNTRIES", f"{country_total:,}")
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">
                <span class="kpi-accent">{value}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# PLOTLY THEME
# ==========================================

chart_layout = dict(
    template="plotly_dark",
    paper_bgcolor="#191919",
    plot_bgcolor="#191919",
    font=dict(color="#DDDDDD"),
    margin=dict(l=35, r=25, t=45, b=45),
    height=350
)


# ==========================================
# CONTENT TYPE CHART
# ==========================================

st.markdown(
    '<div class="section-title">CONTENT DISTRIBUTION</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:
    type_count = filtered_df["type"].value_counts().reset_index()
    type_count.columns = ["Content Type", "Titles"]

    fig = px.pie(
        type_count,
        names="Content Type",
        values="Titles",
        hole=0.65,
        color_discrete_sequence=["#E50914", "#777777"],
        title="Movies vs TV Shows"
    )

    fig.update_layout(**chart_layout)
    fig.update_traces(
        textinfo="percent+label",
        marker=dict(line=dict(color="#191919", width=3))
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# YEAR TREND
# ==========================================

with right:
    year_count = (
        filtered_df["release_year"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    year_count.columns = ["Year", "Titles"]

    fig = px.area(
        year_count,
        x="Year",
        y="Titles",
        title="Content Release Trend"
    )

    fig.update_traces(
        line_color="#E50914",
        fillcolor="rgba(229,9,20,0.18)"
    )

    fig.update_layout(**chart_layout)

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# COUNTRY AND GENRE ANALYSIS
# ==========================================

st.markdown(
    '<div class="section-title">GLOBAL CONTENT INSIGHTS</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:
    country_count = (
        filtered_df[filtered_df["country"] != "Unknown"]["country"]
        .str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(10)
        .sort_values()
        .reset_index()
    )

    country_count.columns = ["Country", "Titles"]

    fig = px.bar(
        country_count,
        x="Titles",
        y="Country",
        orientation="h",
        title="Top 10 Countries",
        color="Titles",
        color_continuous_scale=["#651014", "#E50914"]
    )

    fig.update_layout(**chart_layout)
    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(fig, use_container_width=True)


with right:
    genre_count = (
        filtered_df["listed_in"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(10)
        .sort_values()
        .reset_index()
    )

    genre_count.columns = ["Genre", "Titles"]

    fig = px.bar(
        genre_count,
        x="Titles",
        y="Genre",
        orientation="h",
        title="Top 10 Genres",
        color="Titles",
        color_continuous_scale=["#651014", "#E50914"]
    )

    fig.update_layout(**chart_layout)
    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# CONTENT RATINGS
# ==========================================

st.markdown(
    '<div class="section-title">CONTENT CLASSIFICATION</div>',
    unsafe_allow_html=True
)

rating_count = (
    filtered_df["rating"]
    .value_counts()
    .reset_index()
)

rating_count.columns = ["Rating", "Titles"]

fig = px.bar(
    rating_count,
    x="Rating",
    y="Titles",
    title="Content Ratings Distribution",
    color="Titles",
    color_continuous_scale=["#651014", "#E50914"]
)

fig.update_layout(**chart_layout)
fig.update_layout(coloraxis_showscale=False)

st.plotly_chart(fig, use_container_width=True)


# ==========================================
# SEARCH CATALOGUE
# ==========================================

st.markdown(
    '<div class="section-title">EXPLORE THE CATALOGUE</div>',
    unsafe_allow_html=True
)

search = st.text_input(
    "Search for a movie or TV show",
    placeholder="Enter a title..."
)

if search:
    results = filtered_df[
        filtered_df["title"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

    st.dataframe(
        results[
            ["title", "type", "release_year",
             "rating", "country", "listed_in"]
        ],
        use_container_width=True,
        hide_index=True
    )

else:
    st.caption(
        "Enter a title above to explore the Netflix catalogue."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center; color:#777777; padding:15px;">
    NETFLIX ANALYTICS STUDIO
    <br>
    Built with Python | Pandas | Plotly | Streamlit
</div>
""", unsafe_allow_html=True)
