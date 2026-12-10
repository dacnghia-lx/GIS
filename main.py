import argparse
from pathlib import Path

from map_builder import build_map, read_images
from places import DEFAULT_INPUT, read_groups
from spatial_analysis import nearby_counts


def main():
    parser = argparse.ArgumentParser(description="Tạo bản đồ địa điểm Hà Nội")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--images", type=Path, help="CSV gồm name,image_path")
    parser.add_argument("--output", type=Path, default=Path("hanoi_tourism_with_images.html"))
    args = parser.parse_args()
    images = args.images
    if images is None and args.input.resolve() == DEFAULT_INPUT:
        images = Path(__file__).parent / "data/poi_images.csv"
    groups = read_groups(args.input)
    nearby = nearby_counts(groups)
    build_map(groups, read_images(images), nearby).save(str(args.output))
    counts_file = args.output.with_name(args.output.stem + "_buffer_1km.csv")
    nearby.to_csv(counts_file, index=False, encoding="utf-8-sig")
    print(counts_file.resolve())
    print(args.output.resolve())


if __name__ == "__main__":
    main()
