from pathlib import Path

import geopandas as gpd
import pandas as pd


DEFAULT_INPUT = Path(__file__).resolve().parent / "data/hanoi_poi.geojson"


# Reviewed exceptions in the bundled HOT snapshot. Keep the original records for audit.
EXCLUDED = {
    "node/13793120391", "node/12284557543",  # software companies tagged as places of worship
    "node/3370127645", "node/11292362198",  # private family shrine and aquarium shop
    "node/11729278869", "node/2256217991",  # tour office and restaurant tagged as lodging
    "node/4596558896", "node/4504142090", "node/4504141890", "node/4504143990",
    "node/4625719289", "node/977668073", "node/11671689931",  # unclear lodging names
    # One representative per site for nearby aliases (Box, Little Hanoi, Golden Sail, Somerset).
    "node/4333617101", "node/708488342", "node/11671832253", "node/4267811489",
    # Grocery locations within the mapped Vincom Center, TASCO, Smart City and AEON Long Bien malls.
    "node/7147892985", "node/10002340409", "way/1329845845",
    "way/899221486", "way/899387289", "way/899476429",
    "way/1219283152",  # adjacent Quà tặng Tháng Năm polygons
    "node/7763514085",  # HOT places this shop in Hung Yen
}
MARKETS = {
    "chợ đêm", "chợ đồng xuân", "chợ long biên", "chợ hôm", "chợ hàng da",
    "chợ ngọc hà", "chợ hà đông", "chợ hoa quảng bá", "chợ vải ninh hiệp",
    "chợ nhà xanh", "chợ châu long", "chợ nghĩa tân", "chợ mơ",
}


def shopping_mask(points, names):
    mall = points.shop.eq("mall") & names.str.contains(
        r"mall|plaza|vincom|trung tâm (?:thương mại|mua sắm)|^complex 01$|^the loop$|^the linc|^leparc by|^go!")
    grocery = points.shop.isin(["supermarket", "department_store"]) & (
        names.isin(["winmart", "fujimart", "tops market", "mega market", "go!", "siêu thị aeon",
                    "aeon xuân thủy", "siêu thị annam gourmet"])
        | names.str.startswith(("mm mega market", "siêu thị lan chi")))
    market = (points.amenity.eq("marketplace") | points.shop.eq("mall")) & names.isin(MARKETS)
    specialty = points.shop.isin(["gift", "souvenir", "craft"]) | (
        ~points.shop.isin(["", "no", "vacant"]) & names.str.startswith(("ô mai hồng lam", "cửa hàng lụa hà đông")))
    return mall | grocery | market | specialty


def read_groups(path):
    points = gpd.read_file(path)
    required = {"addr_city", "tourism", "amenity", "shop"}
    missing = required.difference(points.columns)
    if missing:
        raise ValueError(f"Thiếu cột: {', '.join(sorted(missing))}")
    if points.crs is None:
        raise ValueError("Thiếu hệ tọa độ CRS")
    points = points.to_crs(4326)
    bundled = Path(path).resolve() == DEFAULT_INPUT
    if bundled:
        layers = [gpd.read_file(DEFAULT_INPUT.with_name(file)).to_crs(4326)
                  for file in ("hanoi_landmarks.geojson", "hanoi_areas.geojson")]
        points = pd.concat([points, *layers], ignore_index=True)
        points = points[~points.id.isin(EXCLUDED)]
    for col in required:
        points[col] = points[col].fillna("").astype(str).str.strip()
    city = points.addr_city.str.contains("Hà Nội", regex=False, case=False)
    points = points[city & points.geom_type.eq("Point") & points.is_valid & ~points.geometry.is_empty]
    points = points[points.geometry.x.between(-180, 180) & points.geometry.y.between(-90, 90)]
    if "id" in points:
        points = points[points.id.isna() | ~points.id.duplicated()]
    points = points.drop_duplicates(subset=[col for col in ("name", "geometry", "amenity", "tourism", "shop") if col in points])
    names = points.get("name", pd.Series("", index=points.index)).fillna("").astype(str).str.strip().str.casefold()
    if bundled:
        points = points[names.ne("")]
        names = names.loc[points.index]
    landmark = points.get("landmark_group", pd.Series("", index=points.index)).fillna("")
    culture = (landmark.eq("culture") | points.tourism.isin(["museum", "gallery", "artwork", "heritage", "monument", "temple", "place_of_worship"])
               | points.amenity.isin(["place_of_worship", "arts_centre"]))
    leisure = (landmark.eq("leisure") | points.tourism.isin(["attraction", "theme_park", "zoo", "park", "aquarium", "picnic_site"])
               | points.amenity.isin(["cinema", "theatre", "nightclub", "karaoke_box", "casino"]))
    lodging = points.tourism.isin(["hotel", "guest_house", "hostel", "resort", "motel", "chalet"])
    lodging |= points.tourism.eq("apartment") & names.str.contains(r"homestay|serviced apartment")
    shopping = shopping_mask(points, names)
    leisure &= ~(shopping & points.amenity.eq("marketplace"))
    # A POI belongs to one group. Prefer the specific cultural or lodging tag.
    return [
        ("Văn hóa - Lịch sử", "red", points[culture]),
        ("Vui chơi - Giải trí", "blue", points[leisure & ~culture & ~lodging]),
        ("Mua sắm", "green", points[shopping & ~culture & ~lodging & ~leisure]),
        ("Lưu trú - Nghỉ dưỡng", "purple", points[lodging & ~culture]),
    ]
