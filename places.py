from pathlib import Path

import geopandas as gpd
import pandas as pd


DEFAULT_INPUT = Path(__file__).resolve().parent / "data/hanoi_poi.geojson"


def read_groups(path):
    points = gpd.read_file(path)
    required = {"addr_city", "tourism", "amenity", "shop"}
    missing = required.difference(points.columns)
    if missing:
        raise ValueError(f"Thiếu cột: {', '.join(sorted(missing))}")
    if points.crs is None:
        raise ValueError("Thiếu hệ tọa độ CRS")
    points = points.to_crs(4326)
    if Path(path).resolve() == DEFAULT_INPUT:
        extra = gpd.read_file(DEFAULT_INPUT.with_name("hanoi_landmarks.geojson")).to_crs(4326)
        points = pd.concat([points, extra], ignore_index=True)
    for col in required:
        points[col] = points[col].fillna("").astype(str).str.strip()
    city = points.addr_city.str.contains("Hà Nội", regex=False, case=False)
    points = points[city & points.geom_type.eq("Point") & points.is_valid & ~points.geometry.is_empty]
    points = points[points.geometry.x.between(-180, 180) & points.geometry.y.between(-90, 90)]
    if "id" in points:
        points = points[points.id.isna() | ~points.id.duplicated()]
    points = points.drop_duplicates(subset=[col for col in ("name", "geometry", "amenity", "tourism", "shop") if col in points])
    landmark = points.get("landmark_group", pd.Series("", index=points.index)).fillna("")
    culture = (landmark.eq("culture") | points.tourism.isin(["museum", "gallery", "artwork", "heritage", "monument", "temple", "place_of_worship"])
               | points.amenity.isin(["place_of_worship", "arts_centre"]))
    leisure = (landmark.eq("leisure") | points.tourism.isin(["attraction", "theme_park", "zoo", "park", "aquarium", "picnic_site"])
               | points.amenity.isin(["cinema", "theatre", "nightclub", "karaoke_box", "casino"]))
    lodging = points.tourism.isin(["hotel", "guest_house", "hostel", "resort", "apartment", "motel", "chalet"])
    shopping = ~points.shop.isin(["", "no", "vacant"]) | points.amenity.eq("marketplace")
    # A POI belongs to one group. Prefer the specific cultural or lodging tag.
    return [
        ("Văn hóa - Lịch sử", "red", points[culture]),
        ("Vui chơi - Giải trí", "blue", points[leisure & ~culture & ~lodging]),
        ("Mua sắm", "green", points[shopping & ~culture & ~lodging & ~leisure]),
        ("Lưu trú - Nghỉ dưỡng", "purple", points[lodging & ~culture]),
    ]
