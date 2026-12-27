"""Run from this folder with streamlit run app.py."""
import json
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
st.set_page_config(page_title="Wars Atlas", page_icon="🌍", layout="wide")
wars = pd.read_csv(ROOT / "wars.csv").sort_values("start_year", kind="stable")
stories = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))


def years(row):
    start, end = row.start_year, row.end_year
    if end < 0:
        return f"{-start}–{-end} BCE"
    if start < 0:
        return f"{-start} BCE–{end} CE"
    return str(start) if start == end else f"{start}–{end}"


# The map uses a simple longitude/latitude grid. Omit the polar margins.
def point(lon, lat):
    return 3 * (180 + lon), 3 * (84 - lat)


@st.cache_data
def coastlines():
    land = json.loads((ROOT / "land.geojson").read_text(encoding="utf-8"))
    paths = []
    for feature in land["features"]:
        for ring in feature["geometry"]["coordinates"]:
            points = [point(lon, lat) for lon, lat in ring]
            paths.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in points) + "Z")
    return "".join(paths)


# Streamlit receives the clicked name and reruns the same Python filter logic.
atlas = st.components.v2.component("atlas", js="""
export default function({parentElement, data, setTriggerValue}) {
  parentElement.innerHTML = data.svg;
  if (data.jump) {
    const reveal = () => {
      const story = document.getElementById('reading');
      if (!story || story.dataset.title !== data.jump) return false;
      story.scrollIntoView({block: 'start'});
      story.focus({preventScroll:true});
      return true;
    };
    if (!reveal()) {
      const observer = new MutationObserver(() => {
        if (reveal()) observer.disconnect();
      });
      observer.observe(document.body, {childList:true, subtree:true, attributes:true});
      setTimeout(() => observer.disconnect(), 2000);
    }
  }
  for (const pin of parentElement.querySelectorAll('[data-war]')) {
    pin.onclick = () => setTriggerValue('pick', pin.dataset.war);
    pin.onkeydown = e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        pin.onclick();
      }
    };
  }
}
""")


def draw_map(matches, selected):
    pins = []
    for row in matches.itertuples():
        x, y = point(row.longitude, row.latitude)
        active = row.name == selected
        label = escape(row.name)
        pin = f"""<g transform="translate({x},{y})" role="button" tabindex="0"
                    data-war="{label}" aria-label="{label}">
            <title>{label} · {years(row)}</title>
            <circle r="13" fill="{'#ffc25a' if active else 'transparent'}" opacity=".65"/>
            <circle r="{8 if active else 5.5}" fill="{'#911f08' if active else '#cb542e'}"
                    stroke="#fff4de" stroke-width="2"/>
            </g>"""
        # Paint the selection last so a nearby pin cannot cover it.
        if active:
            pins.append(pin)
        else:
            pins.insert(0, pin)
    return f"""
    <style>
    svg {{display:block;width:100%;border-radius:14px;background:#17434a}}
    g[role] {{cursor:pointer}}
    g[role]:hover circle, g[role]:focus circle {{fill:#ffca60;opacity:1}}
    text {{font:italic 17px Georgia;fill:#9dbcb9;letter-spacing:2px;text-anchor:middle}}
    </style>
    <svg viewBox="0 0 1080 450" xmlns="http://www.w3.org/2000/svg" aria-label="Conflict locations">
      <defs><pattern id="grid" width="90" height="90" y="72" patternUnits="userSpaceOnUse">
        <path d="M0 90V0H90" fill="none" stroke="#8fb8ba" opacity=".33"/>
      </pattern></defs>
      <rect width="1080" height="450" fill="url(#grid)"/>
      <path d="{coastlines()}" fill="#ded9bd" fill-rule="evenodd"/>
      <text x="126" y="261">Pacific</text><text x="419" y="212">Atlantic</text>
      <text x="756" y="313">Indian</text>
      <g transform="translate(72 374)">
        <text y="-36">N</text><circle r="24" fill="none" stroke="#9dbcb9"/>
        <path d="M0 -30L7 -6L29 0L7 6L0 30L-7 6L-29 0L-7 -6Z" fill="#e5dcbf"/>
        <path d="M0 -30L7 -6L0 0L-7 6L0 30Z" fill="#cb542e"/>
      </g>
      {''.join(pins)}
    </svg>"""


def select_war(name, show_story=True):
    st.session_state.selected = name
    st.session_state.show_story = show_story


def map_click():
    select_war(st.session_state.world.pick)


def read_story(war):
    name = war["name"]
    story = stories[name]
    sections = [
        ("Why it began", story["background"]),
        ("Who made the first move?", story["trigger"]),
        ("How the fighting unfolded", story["course"]),
        ("How it ended", war.conclusion),
        ("What changed afterward", story["legacy"]),
    ]
    body = "".join(f"<h3>{title}</h3><p>{escape(content)}</p>" for title, content in sections)
    sources = "".join(
        f'<li><a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)} ↗</a></li>'
        for label, url in story["sources"].items()
    )
    st.html(f"""
    <article id="reading" tabindex="-1" data-title="{escape(name)}">
        <a href="#atlas-top">↑ Back to the map and list</a>
        <div class="kicker">{years(war)} &nbsp; / &nbsp; {war.continent} · {war.era}</div>
        <h2>{escape(name)}</h2>
        <p class="intro">{escape(war.summary)}</p>
        <p class="parties"><strong>Main parties</strong><br>{escape(war.parties)}</p>
        {body}
        <footer><h3>References and further reading</h3><ul>{sources}</ul>
        <a href="#atlas-top">↑ Explore another conflict</a></footer>
    </article>
    """)


st.html("""<style>
.block-container {max-width:1400px;padding:2.4rem 4% 3rem}
header[data-testid="stHeader"] {background:transparent;height:2rem}
h1,h2,h3 {font-family:Georgia,serif!important;font-weight:500!important}
h1 {font-size:3.3rem!important;letter-spacing:-2px;padding:0!important;margin:0 0 .25rem!important}
h2 {font-size:1.95rem!important;line-height:1.1!important;padding:0!important}
.kicker {color:#a63e20;font: bold 12px Arial;letter-spacing:2px;text-transform:uppercase}
#reading {max-width:800px;margin:1.5rem auto;padding:1rem 0 3rem;border-top:3px solid #b14425;scroll-margin-top:3rem;outline:none}
#reading .kicker {margin:1.6rem 0 .8rem}
#reading h2 {font-size:clamp(2.2rem,5vw,3.6rem)!important;margin:0}
#reading h3 {margin:1.5rem 0 .4rem;padding:0;font-size:1.6rem}
#reading p {font-size:1.1rem;line-height:1.75;margin:0 0 1rem}
#reading .intro {font:1.35rem/1.5 Georgia,serif;margin:1rem 0}
#reading .parties {background:#efece2;padding:1rem;border-left:3px solid #b14425;font-size:1rem}
#reading footer {margin-top:2rem;border-top:1px solid #d6d3c6}
#reading a {color:#9a391b;text-underline-offset:3px}
#atlas-top {scroll-margin-top:3rem}
.stButton button {justify-content:flex-start;text-align:left}
</style>""")
st.html('<h1 id="atlas-top">Wars Atlas</h1>Choose a map marker or conflict title to read the full story below.')
place, period = st.columns(2)
continent = place.selectbox("Continent", ["All continents", *sorted(wars.continent.unique())])
era = period.selectbox("Era", ["All eras", "Ancient", "Medieval", "Pre-modern", "Modern"],
                       help="By start year • Ancient before 500 CE • Medieval 500–1499 • Pre-modern 1500–1788 • Modern from 1789")

# Each filter narrows the rows left by the previous one.
matches = wars
if continent != "All continents":
    matches = matches[matches.continent == continent]
if era != "All eras":
    matches = matches[matches.era == era]

if "selected" not in st.session_state:
    select_war("Jacobite rising of 1745", False)
if not matches.empty and st.session_state.selected not in matches.name.values:
    select_war(matches.iloc[0]["name"], False)
selected = st.session_state.selected

left, right = st.columns([1.85, 1], gap="large")
with left:
    atlas(data={"svg": draw_map(matches, selected),
                "jump": selected if st.session_state.pop("show_story", False) else None},
          key="world", on_pick_change=map_click)
    st.caption(f"{len(matches)} of {len(wars)} conflicts  ·  Each dot marks one location. Use the index for overlapping dots.")
with right:
    if matches.empty:
        st.info("No entries for this combination yet. Try All eras or All continents.")
    else:
        st.html(f'<div class="kicker">Chronological index · {len(matches)}</div>')
        with st.container(height=335, border=False):
            for row in matches.itertuples():
                st.button(
                    f"{years(row)}  ·  {row.name}", key=row.name, width="stretch",
                    type="primary" if row.name == selected else "secondary",
                    on_click=select_war, args=(row.name,),
                )

if not matches.empty:
    read_story(matches[matches.name == selected].iloc[0])

with st.expander("About the collection and eras"):
    st.markdown("""
    This sample counts entries in the CSV. It cannot tell us how many wars have ever
    been fought. One representative site determines each continent, even when
    fighting crossed oceans. Dates can vary by historical convention.

    **Eras by start year** · Ancient before 500 CE · Medieval 500–1499 ·
    Pre-modern 1500–1788 · Modern from 1789. These are browsing categories
    and do not reflect every region’s historical periods.

    Map data from [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/).
    """)

