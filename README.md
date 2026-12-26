# Wars Atlas

Explore a sample of 39 historical conflicts. The opening selection is the Jacobite rising of 1745.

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
5. Try adding one well-sourced row. Use a unique name, quote fields containing commas, save as UTF-8 and refresh. Check that the total increases and that the new entry appears under both filters.

## Design choices

Streamlit reruns the script on interaction. Session state remembers the selected name. A small JavaScript component sends map clicks to Python. The map uses the [Natural Earth 1:110m land dataset](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson), stored locally under its [public domain terms](https://www.naturalearthdata.com/about/terms-of-use/).

A single site represents each conflict, including global wars. The era is assigned by start year using cutoffs of 500, 1500 and 1789 CE. Keep those conventions consistent when editing the CSV. Dates, principal parties and outcomes are abbreviated. The app lists selected references. A useful research step before public release is to verify each entry and record a source per row.

## Engineering checks

Run `python -m unittest -v` in the activated environment. The tests validate record identity, dates, era boundaries and map coordinates. Streamlit's test runner checks all continent and era combinations against the CSV, including empty results and selection changes. To check the browser component separately, click the Falklands marker and confirm the heading changes to Falklands War.

## Storage and retrieval

The collection is small and read-only. A versioned CSV keeps data changes reviewable alongside code and allows rollback to a known release. Each interaction reads the file and filters rows in memory. No model API calls or inference tokens are needed to browse the atlas. If latency becomes a concern, measure file loading and rendering separately. If multiple editors need concurrent updates, revisit storage and use stable IDs before adding relational tables.

## Portfolio note

I built an interactive history atlas with Python, pandas and Streamlit. The most important data modeling choice was how to represent wars that spanned continents. Choosing one location made counting simple but left other theaters out of regional results. A future version could store locations in a separate table linked by conflict ID and count distinct conflicts.

