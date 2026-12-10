import geopandas as gpd


def read_groups(path):
    points = gpd.read_file(path)
    required = {"addr_city", "tourism", "amenity", "shop"}
    missing = required.difference(points.columns)
    if missing:
        raise ValueError(f"Thiếu cột: {', '.join(sorted(missing))}")
    if points.crs is None:
        raise ValueError("Thiếu hệ tọa độ CRS")
    points = points.to_crs(4326).fillna({col: "" for col in required})
    city = points.addr_city.str.contains("Hà Nội", regex=False)
    points = points[city & points.geom_type.eq("Point") & ~points.geometry.is_empty]
    return [
        ("Văn hóa - Lịch sử", "red", points[points.tourism.isin(["museum", "artwork", "heritage", "monument", "temple", "place_of_worship"])]),
        ("Vui chơi - Giải trí", "blue", points[points.tourism.isin(["attraction", "theme_park", "zoo", "park"]) | points.amenity.isin(["cinema", "theatre"])]),
        ("Mua sắm", "green", points[points.shop.ne("")]),
        ("Lưu trú - Nghỉ dưỡng", "purple", points[points.tourism.isin(["hotel", "guest_house", "hostel", "resort"])]),
    ]
