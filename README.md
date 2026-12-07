# GameStats

An interactive Streamlit dashboard for exploring video game sales by release year, genre, platform, publisher, and market region.

## What you can explore

- Filter games by release year, genre, platform, and publisher.
- Compare sales in North America, Europe, Japan, other regions, or worldwide.
- Track yearly sales, compare genres, explore platform/genre relationships, and inspect top games.
- Read automatically generated highlights and download the filtered records as CSV.

## Live dashboard

Open the [GameStats dashboard](https://gamescope-analytics-5ydcjg9jvppurpjxeigest.streamlit.app/).

## Screenshots

![GameStats overview with KPI cards and insight callout](screenshots/dashboard-overview.jpg)

![Interactive trend and comparison charts](screenshots/charts-detail.jpg)

## Business recommendations

These recommendations use only the included 250-game top-ranked sample. Treat them as historical hypotheses to investigate with a complete, current dataset rather than as a description of today's market.

1. **Localize genre promotion by region.** In this sample, shooters lead North American sales (206.6M units), action leads European sales (122.4M), and role-playing games lead Japanese sales (100.9M). Publishers can use regional genre mix to plan local marketing and launch materials, then validate with recent regional data.
2. **Compare platform portfolios before allocating support.** The Wii has the highest sample sales (394.9M units), followed by Xbox 360 (278.8M), PS3 (251.6M), and DS (250.8M). Use the platform filter to compare which genres carried each historical platform, and use current platform sales before making new investment decisions.
3. **Keep the portfolio balanced across leading genres.** Action (368.5M), shooter (352.9M), and platform games (352.8M) are close in this sample, with role-playing next (312.5M). Publishers can maintain a mix across proven genres and test new releases against platform and regional patterns rather than relying on a single category.

## Dataset

The dashboard includes a **250-row sample** from the **Global Video Game Sales** dataset. These are the first 250 entries in the source's worldwide rank order, with regional/global sales figures in millions of units. The dataset card identifies VGChartz as the source and marks the mirror CC0 1.0. Sales are historical estimates, and coverage varies by period and region. The dataset does not include review scores, so this dashboard focuses on sales rather than ratings. Since this project uses the top-ranked sample, its charts describe those selected games rather than the full market.

The included `data/vgsales.csv` is ready to use. For analysis of the full source, download `vgsales.csv` from the [Hugging Face dataset files](https://huggingface.co/datasets/haoxianc/thedevastator_global-video-game-sales) and replace the sample at `data/vgsales.csv`.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The app loads `data/vgsales.csv` using a path relative to `app.py` and caches the parsed data with `st.cache_data`.

## Deploy

Push the repository to GitHub, then create a Streamlit Community Cloud app using `app.py` as the entry point. Add no secrets; the app reads its included CSV locally.

## Project structure

```text
.
├── app.py
├── data/
│   └── vgsales.csv
├── requirements.txt
└── README.md
```

## Data citation

- Kaggle source: [Global Video Game Sales by The Devastator](https://www.kaggle.com/datasets/thedevastator/global-video-game-sales)
- Dataset mirror and license details: [Hugging Face dataset card](https://huggingface.co/datasets/haoxianc/thedevastator_global-video-game-sales)

