"""Rebuild the optional Hanoi tourism layer from the HOT Vietnam GeoPackage."""
import argparse
from pathlib import Path

import geopandas as gpd

DATA = Path(__file__).resolve().parent / "data"

# Curated additions keep individual buildings of a single attraction out of the count.
HERITAGE = {
    "Nhà thờ Lớn", "Nhà thờ Cửa Bắc", "Đền Quán Thánh", "Đền Ngọc Sơn",
    "Chùa Trấn Quốc", "Chùa Một Cột", "Nhà sàn Bác Hồ", "Nhà D67",
    "Quảng trường Ba Đình", "Đoan Môn", "Thành cổ Sơn Tây", "Di tích Thành Cổ Loa",
    "Tháp Hòa Phong", "Cầu Thê Húc", "Biệt thự 49 Trần Hưng Đạo", "Tháp nước Hàng Đậu",
}
RECREATION = {"Phố đường tàu Hà Nội", "Vườn Thực vật Hà Nội", "Vinpearl Aquarium Times City"}


def extract(path):
    areas = gpd.read_file(path, layer="points_of_interest",
                          where="adm1_pcode = 'VN101' AND name IS NOT NULL",
                          columns=["id", "name", "tourism", "shop", "amenity", "addr_street", "adm1_pcode"])
    areas = areas[areas.geom_type.isin(["Polygon", "MultiPolygon"]) & areas.is_valid
                  & ~areas.geometry.is_empty].to_crs(4326).copy()
    areas["name"] = areas.name.str.strip()
    areas["landmark_group"] = ""
    areas.loc[areas.name.isin(HERITAGE), "landmark_group"] = "culture"
    areas.loc[areas.name.isin(RECREATION), "landmark_group"] = "leisure"
    selected = (areas.landmark_group.ne("") | areas.tourism.isin(["museum", "gallery", "theme_park"])
                | areas.amenity.isin(["theatre", "cinema", "arts_centre", "marketplace"])
                | areas.shop.isin(["mall", "department_store", "supermarket", "gift"]))
    existing = gpd.read_file(DATA / "hanoi_landmarks.geojson")
    areas = areas[selected & ~areas.id.isin(existing.id)].copy()
    areas["addr_city"] = "Hà Nội"
    areas["source"] = "https://www.openstreetmap.org/" + areas.id
    areas.geometry = areas.geometry.representative_point()
    return areas.sort_values("id")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gpkg", type=Path)
    args = parser.parse_args()
    layer = extract(args.gpkg)
    (DATA / "hanoi_areas.geojson").write_text(
        layer.to_json(drop_id=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(layer)} vùng ứng viên")
