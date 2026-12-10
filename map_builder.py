import base64
import csv
import json
import mimetypes
from pathlib import Path

from spatial_analysis import add_analysis, nearby_counts

import folium
from folium.plugins import LocateControl, MarkerCluster


def read_images(csv_path):
    if csv_path is None:
        return {}
    with csv_path.open(encoding="utf-8-sig", newline="") as source:
        return {row["name"].strip(): (csv_path.parent / row["image_path"].strip(), row.get("credit", ""),
                                      row.get("source_url", ""), row.get("license_url", ""))
                for row in csv.DictReader(source) if row["image_path"].strip()}


def build_map(groups, images, nearby=None):
    result = folium.Map(location=[21.0285, 105.8542], zoom_start=12, tiles="OpenStreetMap")
    if nearby is None:
        nearby = nearby_counts(groups)
    analysis_panel = add_analysis(result, groups, nearby)
    scripts = []
    for icon, (label, color, rows) in zip(("book", "film", "shopping-cart", "bed"), groups):
        layer = folium.FeatureGroup(label).add_to(result)
        cluster = MarkerCluster().add_to(layer)
        for index, row in rows.iterrows():
            row = row.dropna()
            name = str(row.get("name", "Không tên")).strip()
            lat, lon = row.geometry.y, row.geometry.x
            marker = folium.Marker([lat, lon], icon=folium.Icon(color=color, icon=icon, prefix="fa")).add_to(cluster)
            path, credit, source_url, license_url = images.get(name, (None, "", "", ""))
            photo = None
            if path and path.is_file():
                mime = mimetypes.guess_type(path)[0]
                if mime in {"image/jpeg", "image/png", "image/webp"}:
                    photo = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
            data = [name, label, str(row.get("addr_street", row.get("addr_stree", ""))), lat, lon,
                    photo, credit, source_url, license_url]
            if index in nearby.index:
                data.append({"culture": int(nearby.at[index, "culture"]),
                             "leisure": int(nearby.at[index, "leisure"])})
            payload = json.dumps(data).replace("<", r"\u003c")
            scripts.append(f"{marker.get_name()}.on('click', () => showPlace(...{payload}));")
    locate = LocateControl(strings={"title": "Vị trí của tôi"}).add_to(result)
    folium.LayerControl(collapsed=False).add_to(result)
    root = result.get_root()
    assets = Path(__file__).parent
    root.header.add_child(folium.Element("<title>Bản đồ du lịch Hà Nội</title><style>" +
                                         (assets / "ui.css").read_text(encoding="utf8") + "</style>"))
    root.html.add_child(folium.Element((assets / "panel.html").read_text(encoding="utf8").replace("<!-- analysis -->", analysis_panel)))
    js = (assets / "ui.js").read_text(encoding="utf8")
    setup = f"const map = {result.get_name()};\nconst locateControl = {locate.get_name()};\n"
    root.script.add_child(folium.Element("document.addEventListener('DOMContentLoaded', () => {\n" +
                                         setup + js + "\n" + "\n".join(scripts) + "\n});"))
    return result
