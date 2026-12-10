import argparse
from pathlib import Path

from map_builder import build_map, read_images
from places import read_groups


def main():
    parser = argparse.ArgumentParser(description="Tạo bản đồ địa điểm Hà Nội")
    parser.add_argument("--input", type=Path, default=Path(__file__).parent / "data/hanoi_poi.geojson")
    parser.add_argument("--images", type=Path, help="CSV gồm name,image_path")
    parser.add_argument("--output", type=Path, default=Path("hanoi_tourism_with_images.html"))
    args = parser.parse_args()
    images = args.images
    if images is None and args.input.resolve() == (Path(__file__).parent / "data/hanoi_poi.geojson").resolve():
        images = Path(__file__).parent / "data/poi_images.csv"
    build_map(read_groups(args.input), read_images(images)).save(str(args.output))
    print(args.output.resolve())


if __name__ == "__main__":
    main()
