from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "vgsales.csv"
REGIONS = {"North America": "NA_Sales", "Europe": "EU_Sales", "Japan": "JP_Sales", "Other regions": "Other_Sales"}

st.set_page_config(page_title="GameStats | Video Game Market Explorer", page_icon="🎮", layout="wide")


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    data = pd.read_csv(path)
    required = {"Name", "Platform", "Year", "Genre", "Publisher", "Global_Sales", *REGIONS.values()}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing))}")
    data["Year"] = pd.to_numeric(data["Year"], errors="coerce")
    for column in ["Global_Sales", *REGIONS.values()]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data = data.dropna(subset=["Year", "Global_Sales", "Genre", "Platform"])
    data["Year"] = data["Year"].astype(int)
    return data


st.markdown("<div class='eyebrow'>INTERACTIVE MARKET EXPLORER</div>", unsafe_allow_html=True)
st.title("🎮 GameStats")
st.caption("Explore the history of video game sales across platforms, genres, publishers, and regions.")
st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at 15% 0%, #172b50 0%, #0b1220 45%); color:#f4f7ff;}
.block-container {padding-top:2.2rem; max-width:1450px;}
.eyebrow {letter-spacing:.17em;color:#8db5ff;font-size:.72rem;font-weight:700;}
div[data-testid='stMetric'] {background:linear-gradient(145deg,#17243a,#101a2b);border:1px solid #2a3d5c;padding:18px 20px;border-radius:16px;}
div[data-testid='stMetricLabel'] {color:#a6b7d1;}
section[data-testid='stSidebar'] {background:#101a2b;}
</style>
""", unsafe_allow_html=True)

if not DATA_PATH.exists():
    st.error("The dataset is missing. Place `vgsales.csv` inside the `data/` folder.")
    st.info("See README.md for the source and setup steps.")
    st.stop()

try:
    raw = load_data(str(DATA_PATH))
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

st.sidebar.header("Explore the data")
years = st.sidebar.slider("Release year", int(raw.Year.min()), int(raw.Year.max()), (int(raw.Year.min()), int(raw.Year.max())))
genres = st.sidebar.multiselect("Genre", sorted(raw.Genre.dropna().unique()), default=sorted(raw.Genre.dropna().unique()))
platforms = st.sidebar.multiselect("Platform", sorted(raw.Platform.dropna().unique()), default=sorted(raw.Platform.dropna().unique()))
publishers = st.sidebar.multiselect("Publisher", sorted(raw.Publisher.dropna().unique()), default=sorted(raw.Publisher.dropna().unique()))
region = st.sidebar.selectbox("Sales region", ["Worldwide", *REGIONS.keys()])
sales_col = "Global_Sales" if region == "Worldwide" else REGIONS[region]

filtered = raw[raw.Year.between(years[0], years[1]) & raw.Genre.isin(genres) & raw.Platform.isin(platforms) & raw.Publisher.isin(publishers)].copy()
if filtered.empty:
    st.warning("No games match these filters. Try expanding the year range or selecting more genres, platforms, or publishers.")
    st.stop()

total_sales = filtered[sales_col].sum()
all_sales = raw.loc[raw.Year.between(years[0], years[1]), sales_col].sum()
top_game = filtered.loc[filtered[sales_col].idxmax()]
platform_totals = filtered.groupby("Platform")[sales_col].sum()
top_platform = platform_totals.idxmax()
platform_share = platform_totals.max() / all_sales * 100 if all_sales else 0
period_length = years[1] - years[0] + 1
prior_start, prior_end = years[0] - period_length, years[0] - 1
prior = raw[raw.Year.between(prior_start, prior_end) & raw.Genre.isin(genres) & raw.Platform.isin(platforms) & raw.Publisher.isin(publishers)][sales_col].sum()
delta = (total_sales - prior) / prior * 100 if prior else None

cards = st.columns(2)
cards[0].metric(f"{region} sales", f"{total_sales:,.1f}M", f"{delta:+.1f}% vs. prior period" if delta is not None else None)
cards[1].metric("Games in view", f"{len(filtered):,}")
cards = st.columns(2)
cards[0].metric("Top-selling game", f"{top_game.Name} ({top_game[sales_col]:.1f}M)")
cards[1].metric("Leading platform", f"{top_platform} ({platform_share:.1f}%)")

yearly = filtered.groupby("Year", as_index=False)[sales_col].sum()
genre_sales = filtered.groupby("Genre", as_index=False)[sales_col].sum().sort_values(sales_col, ascending=False)
platform_genre = filtered.groupby(["Platform", "Genre"], as_index=False)[sales_col].sum()
best_year = yearly.loc[yearly[sales_col].idxmax()]
best_genre = genre_sales.iloc[0]
comparison_note = f"Sales are {delta:+.1f}% versus the previous equal-length period." if delta is not None else "No earlier equal-length period is available for this year selection."
st.info(f"**Insight:** {best_genre.Genre} leads the selected view with **{best_genre[sales_col]:,.1f}M** sales. The strongest release year is **{int(best_year.Year)}** ({best_year[sales_col]:,.1f}M). The leading platform is **{top_platform}**. {comparison_note}")

left, right = st.columns(2)
with left:
    st.subheader("Sales over time")
    st.plotly_chart(px.line(yearly, x="Year", y=sales_col, markers=True, labels={sales_col: "Sales (millions)"}, template="plotly_dark", color_discrete_sequence=["#67e8f9"]), use_container_width=True)
with right:
    st.subheader("Genre comparison")
    st.plotly_chart(px.bar(genre_sales, x=sales_col, y="Genre", orientation="h", labels={sales_col: "Sales (millions)"}, template="plotly_dark", color=sales_col, color_continuous_scale="Tealgrn"), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Platform × genre relationship")
    st.plotly_chart(px.density_heatmap(platform_genre, x="Genre", y="Platform", z=sales_col, histfunc="sum", color_continuous_scale="Viridis", labels={sales_col: "Sales (millions)"}, template="plotly_dark"), use_container_width=True)
with right:
    st.subheader("Top games in this view")
    top_games = filtered.nlargest(15, sales_col).sort_values(sales_col)
    st.plotly_chart(px.bar(top_games, x=sales_col, y="Name", orientation="h", color="Platform", hover_data=["Year", "Genre", "Publisher"], labels={sales_col: "Sales (millions)"}, template="plotly_dark"), use_container_width=True)

st.subheader("Filtered records")
st.caption(f"Showing {len(filtered):,} games · sales are reported in millions of units.")
st.dataframe(filtered.sort_values(sales_col, ascending=False), use_container_width=True, hide_index=True)
st.download_button("⬇ Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), file_name="gamestats_filtered_games.csv", mime="text/csv")
st.caption("Source: VGChartz video game sales dataset, distributed via Hugging Face. Historical estimates; coverage and reporting vary by market and year.")

