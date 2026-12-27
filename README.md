# Wars Atlas

**[Open the live Wars Atlas app](https://wars-atlas.streamlit.app/)**

Explore 39 historical conflicts by continent and era. Choose a map marker or a title in the chronological index to jump to the full article on the same page. Each article covers the background, opening actions, turning points, settlement and aftermath, with conflict-specific references at the end.

## Run on Windows

From this folder, use the existing virtual environment.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

For a fresh checkout, run these two commands first.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## A five-minute walkthrough

1. Choose Europe and Pre-modern. Find the Jacobite rising in the list and click the dot in Scotland.
2. Open wars.csv and locate that same row. Latitude and longitude place the dot near Culloden. Negative years mean BCE.
3. In app.py, find `matches = wars`. Each dropdown narrows the table. The map, count and list all use the same filtered rows.
4. Change to Oceania and Ancient. The empty message describes a gap in this sample. It says nothing about whether conflicts happened there.
5. To add an entry, give it a unique name in `wars.csv` and use the identical name as a key in `stories.json`. Follow the existing article fields and include sources. Save both files as UTF-8 and run the tests.

## Design choices

Streamlit reruns the script on interaction. Session state remembers the selected name. A small JavaScript component sends map clicks to Python. The map uses the [Natural Earth 1:110m land dataset](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson), stored locally under its [public domain terms](https://www.naturalearthdata.com/about/terms-of-use/).

A single site represents each conflict, including global wars. The era is assigned by start year using cutoffs of 500, 1500 and 1789 CE. Keep those conventions consistent when editing the CSV. The articles synthesize selected events. Sources include museums, institutional histories, reference works and further reading. Dates and interpretations can differ across sources.

## Engineering checks

Run `python -m unittest -v` in the activated environment. The tests validate record identity, dates, era boundaries and map coordinates. Streamlit's test runner checks all filter combinations and opens every article to verify its text and reference links render. To check browser navigation, click the Falklands marker, confirm the page scrolls to Falklands War, then return to the map and choose a different title from the index.

## Storage and retrieval

The collection is small and read-only. A versioned CSV keeps data changes reviewable alongside code and allows rollback to a known release. Each interaction reads the file and filters rows in memory. No model API calls or inference tokens are needed to browse the atlas. If latency becomes a concern, measure file loading and rendering separately. If multiple editors need concurrent updates, revisit storage and use stable IDs before adding relational tables.

## Portfolio note

I built an interactive history atlas with Python, pandas and Streamlit. The most important data modeling choice was how to represent wars that spanned continents. Choosing one location made counting simple but left other theaters out of regional results. A future version could store locations in a separate table linked by conflict ID and count distinct conflicts.
