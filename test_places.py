import unittest

from places import DEFAULT_INPUT, read_groups
from spatial_analysis import nearby_counts


class TourismMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = read_groups(DEFAULT_INPUT)
        cls.culture, cls.leisure, cls.shops, cls.lodging = [rows for _, _, rows in cls.groups]

    def test_shopping_destinations(self):
        names = set(self.shops.name)
        self.assertTrue({"Chợ Đêm", "Chợ Đồng Xuân", "Vincom Mega Mall Royal City",
                         "Mỹ Nghệ Nguyễn Gia", "Cửa hàng Lụa Hà Đông"} <= names)
        self.assertFalse({"Pet Mart Kim Mã", "Thế giới di động", "WinMart+", "Circle K"} & names)
        self.assertFalse(set(self.shops.shop) & {"car_repair", "hairdresser", "convenience"})

    def test_reviewed_locations(self):
        self.assertIn("Nhà tù Hỏa Lò", set(self.culture.name))
        self.assertIn("Nhà hát Tuổi Trẻ 2", set(self.leisure.name))
        self.assertNotIn("Ha Giang Majestic Tours Office", set(self.lodging.name))
        self.assertIn("Smart Homestay", set(self.lodging.name))
        ids = [i for _, _, rows in self.groups for i in rows.id]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids.count("way/339936730"), 1)

    def test_buffer_against_direct_distances(self):
        result = nearby_counts(self.groups)
        hotels = self.lodging.to_crs(32648)
        for column, layer in [("culture", self.culture), ("leisure", self.leisure)]:
            targets = layer.to_crs(32648).geometry
            expected = [int((targets.distance(point) <= 1000).sum()) for point in hotels.geometry]
            self.assertEqual(result[column].tolist(), expected)
        grand = result.loc[result.id == "node/9980248117", ["culture", "leisure", "total"]]
        self.assertEqual(grand.values.tolist(), [[0, 3, 3]])

    def test_demo_stays_separate(self):
        demo = read_groups(DEFAULT_INPUT.with_name("demo.geojson"))
        self.assertEqual([len(rows) for _, _, rows in demo], [1, 1, 1, 1])


if __name__ == "__main__":
    unittest.main()
