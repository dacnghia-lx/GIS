from html import escape

import folium
from folium.plugins import HeatMap
import pandas as pd


def nearby_counts(groups):
    hotels = groups[3][2]
    metric = hotels.to_crs(32648)
    result = pd.DataFrame(index=hotels.index)
    for column in ("id", "name"):
        result[column] = hotels.get(column)
    result["latitude"] = hotels.geometry.y
    result["longitude"] = hotels.geometry.x
    for column, (_, _, rows) in zip(("culture", "leisure"), groups[:2]):
        # UTM 48N uses metres. Include the boundary and retain hotels with zero hits.
        pairs = rows.to_crs(32648).sindex.query(metric.geometry, predicate="dwithin", distance=1000)
        counts = pd.Series(metric.index.take(pairs[0])).value_counts()
        result[column] = counts.reindex(result.index, fill_value=0)
    result["total"] = result.culture + result.leisure
    return result


def add_analysis(result, groups, nearby):
    points = [(p.y, p.x) for _, _, rows in groups for p in rows.geometry]
    if points:
        HeatMap(points, name="Mật độ địa điểm", show=False, radius=20).add_to(result)
    buffers = folium.FeatureGroup(name="Vùng đệm lưu trú · 1 km", show=False).add_to(result)
    for row in nearby.itertuples():
        name = escape(str(row.name)) if pd.notna(row.name) else "Cơ sở lưu trú"
        detail = f"{name}: {row.culture} điểm văn hóa, {row.leisure} điểm giải trí trong 1 km."
        folium.Circle([row.latitude, row.longitude], radius=1000, color="#674882",
                      weight=1, fill=True, fill_opacity=0.035, tooltip=detail).add_to(buffers)
    bars = []
    for label, color, rows in groups:
        pct = 100 * len(rows) / len(points) if points else 0
        bars.append(f'<div>{label}: {len(rows)} ({pct:.2f}%)</div>'
                    f'<progress aria-label="{label}" style="accent-color:{color};width:100%" max="100" value="{pct}"></progress>')
    count = int((nearby.total >= 5).sum())
    return (f'<details><summary>Phân tích {len(points)} địa điểm</summary>' + "".join(bars) +
            f'<p>{count}/{len(nearby)} cơ sở lưu trú có ít nhất 5 điểm văn hóa hoặc giải trí '
            'trong bán kính 1 km đường chim bay. Bật lớp vùng đệm để xem từng cơ sở.</p></details>')
