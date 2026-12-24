# GIS Hà Nội

Dự án tạo bản đồ HTML từ dữ liệu địa điểm Hà Nội. Nhấn vào điểm để xem thông tin, ảnh nếu có và tìm đường từ vị trí của bạn.

## Luồng hoạt động

Python tính sẵn các thống kê GIS khi chạy `main.py`. Khi người dùng chọn điểm đến và phương tiện, trình duyệt mới gửi yêu cầu tìm đường đến OSRM.

```mermaid
flowchart TD
    subgraph build["Tạo bản đồ bằng Python"]
        run["Chạy main.py"] --> input["Đọc GeoJSON đầu vào"]
        extra["Địa danh bổ sung và điểm đại diện của các vùng"] -->|Chỉ với dữ liệu mặc định| input
        input --> groups["Lọc điểm Hà Nội, bỏ trùng và phân thành 4 nhóm"]
        groups --> nearby["Đếm điểm văn hóa và giải trí trong bán kính 1 km quanh từng cơ sở lưu trú"]
        nearby --> csv["Xuất CSV kết quả theo cơ sở lưu trú"]
        groups --> render["Folium tạo bản đồ, biểu đồ tỷ lệ và lớp mật độ"]
        nearby -->|Lớp vùng đệm| render
        photos["CSV nguồn ảnh và tệp ảnh"] -->|Ghép theo tên địa điểm| render
        render --> html["hanoi_tourism_with_images.html"]
    end

    subgraph browser["Sử dụng bản đồ trong trình duyệt"]
        openMap["Mở bản đồ"] --> explore["Lọc nhóm, xem ảnh và bật các lớp phân tích"]
        openMap --> selectPoi["Chọn địa điểm và phương tiện"]
        selectPoi --> origin["Lấy vị trí GPS hoặc dùng điểm xuất phát đã nhập"]
        origin -->|GPS lỗi| manual["Nhập tọa độ hoặc chọn điểm trên bản đồ"]
        origin -->|Có tọa độ| route["Gọi OSRM theo phương tiện"]
        manual --> route
        route --> result["Vẽ tuyến, hiển thị từng chặng và ước tính thời gian theo t = d/v"]
    end

    html --> openMap
```

## Bản đồ từ dữ liệu HOT

Mở [hanoi_tourism_with_images.html](./hanoi_tourism_with_images.html) để xem 541 địa điểm. Bốn lớp gồm Văn hóa - Lịch sử (77), Vui chơi - Giải trí (61), Mua sắm (74) và Lưu trú - Nghỉ dưỡng (329). Trình duyệt cần Internet để tải bản đồ nền, thư viện giao diện và tuyến đường.

[Bản GeoPackage toàn quốc](https://github.com/dacnghia-lx/GIS/raw/3729c317c61359491dad223d4e72799116e08699/data/hotosm_vnm_points_of_interest_osm_gpkg.zip) dùng dữ liệu OpenStreetMap ngày 01/12/2026, do HOT xuất ngày 03/12/2026. Trong 138.468 đối tượng có 94.794 đối tượng dạng điểm. [Tệp GeoJSON Hà Nội](./data/hanoi_poi.geojson) giữ 3.171 điểm có `addr_city` chứa đúng chuỗi `Hà Nội`. Điểm thiếu tên thành phố hoặc ghi theo cách khác có thể bị bỏ sót.

Dữ liệu © OpenStreetMap contributors, giấy phép [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Bộ POI Việt Nam của HOT trên HDX](https://data.humdata.org/dataset/hotosm_vnm_points_of_interest).

## Rà soát dữ liệu và kết quả GIS

Bản đồ gồm **410 điểm từ lớp điểm HOT, 6 địa danh bổ sung và 125 điểm đại diện lấy từ các vùng HOT**. Chương trình kiểm tra hình học, bỏ trùng theo mã hoặc tổ hợp tên, tọa độ và nhãn. Bộ mặc định chỉ hiển thị nơi có tên. Danh sách `EXCLUDED` trong [places.py](./places.py) ghi các mã bị loại khi rà soát, gồm nhãn không khớp tên, chỗ ở khó xác định và một số địa điểm có nhiều bản ghi gần nhau. Việc gộp theo tên và vị trí là nhận định trên bản dữ liệu này, chưa xác minh tại thực địa.

[extract_areas.py](./extract_areas.py) lấy Polygon và MultiPolygon hợp lệ, có tên và mã hành chính Hà Nội `VN101` từ GeoPackage trên. Chương trình chọn bảo tàng, phòng tranh, nhà hát, rạp phim, khu vui chơi, các địa danh chọn theo tên và các vùng mua sắm cần xét. Hàm `representative_point()` lấy một điểm trong mỗi vùng. [Lớp trích xuất](./data/hanoi_areas.geojson) lưu 260 ứng viên kèm mã và liên kết OSM. Sau khi lọc còn 48 điểm văn hóa, 34 điểm giải trí và 43 điểm mua sắm từ lớp này. Không bổ sung vùng lưu trú trong đợt rà soát này.

Để tạo lại lớp vùng, giải nén đúng bản GeoPackage đã liên kết, sau đó chạy hai lệnh sau trong môi trường đã cài thư viện. Nếu chỉ tạo lại bản đồ, dùng lớp GeoJSON có sẵn và bỏ qua lệnh đầu.

```bash
python extract_areas.py points_of_interest.gpkg
python main.py
```

[Tệp địa danh bổ sung](./data/hanoi_landmarks.geojson) ghi mã và nguồn từng điểm. Bảo tàng Dân tộc học, Lăng Chủ tịch Hồ Chí Minh, Nhà hát Lớn và Công viên Thủ Lệ dùng điểm nằm bên trong vùng tương ứng của bản HOT toàn quốc. Văn Miếu dùng tọa độ Wikidata và Hồ Hoàn Kiếm dùng tọa độ địa danh công bố trên Wikipedia. Đây là vị trí đại diện, có thể khác cổng vào. Chỉ bộ dữ liệu mặc định được ghép sáu địa danh này.

- Mở **Phân tích 541 địa điểm** để xem tỷ lệ trên tổng số POI đã phân nhóm. Mỗi điểm thuộc đúng một nhóm. Khi nhãn chồng lấn, ưu tiên văn hóa, lưu trú, giải trí rồi mua sắm. Riêng chợ đã chọn có nhãn điểm tham quan được tính vào mua sắm.
- Bật **Mật độ địa điểm** để xem heatmap của toàn bộ POI đã phân nhóm. Mỗi điểm có trọng số bằng nhau. Có thể tắt các lớp marker để nhìn rõ mật độ. Lưu trú chiếm 60,81% nên ảnh hưởng lớn đến lớp nhiệt. Màu đậm phản ánh mật độ điểm đã chọn, không đo lượt khách.
- Chọn một biểu tượng giường màu tím để xem vòng vàng bán kính 1 km quanh cơ sở lưu trú đó. Bảng địa điểm cho biết số điểm văn hóa và giải trí trong vòng. Chọn cơ sở khác để chuyển vòng vàng, hoặc đóng bảng để ẩn vòng. Phép đếm dùng khoảng cách đường chim bay ≤ 1.000 m trong UTM 48N (EPSG:32648), gồm cả điểm ở biên.
- [CSV kết quả](./hanoi_tourism_with_images_buffer_1km.csv) có một dòng cho mỗi cơ sở lưu trú, gồm mã, tên, tọa độ và số điểm từng nhóm. Có 302/329 cơ sở đạt ít nhất 5 điểm (91,79%) và 11 cơ sở có 0 điểm. Mẫu số gồm toàn bộ cơ sở lưu trú đã phân nhóm, không giới hạn quận trung tâm. Khi đổi `--output`, CSV được ghi cạnh HTML với hậu tố `_buffer_1km.csv`.

## Tạo lại bản đồ trên Windows

Dự án yêu cầu Python 3.11 trở lên. Ví dụ dưới đây dùng Python 3.12. Mở PowerShell tại thư mục chứa `main.py` và chạy các lệnh sau để tạo môi trường riêng và cài thư viện.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Chạy chương trình với dữ liệu mặc định [data/hanoi_poi.geojson](./data/hanoi_poi.geojson) rồi mở kết quả.

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1
```

Mở [bản đồ trên localhost](http://localhost:8000/hanoi_tourism_with_images.html). Dùng nút +/− để đổi mức thu phóng, nhấn vào cụm để xem từng điểm và bật tắt nhóm trong bảng lớp. Nhấn Ctrl+C ở cửa sổ PowerShell để dừng máy chủ. Dùng `--output` nếu muốn ghi HTML sang tệp khác.

## Tìm đường

Chọn địa điểm, nhấn **Ô tô**, **Xe đạp** hoặc **Đi bộ** rồi cho trình duyệt dùng vị trí. Bản đồ gửi tọa độ xuất phát và đích đến cho OSRM. Nút định vị trên bản đồ cũng cho phép xem vị trí trước khi chọn điểm. Dùng HTTPS hoặc localhost để trình duyệt cấp quyền định vị.

Ô tô dùng `router.project-osrm.org`. Xe đạp và đi bộ dùng hai cấu hình OSRM tại `routing.openstreetmap.de/routed-bike` và `routing.openstreetmap.de/routed-foot`. [Cấu hình dịch vụ](https://routing.openstreetmap.de/about.html).

Để bỏ qua GPS, nhấn **Chọn điểm xuất phát trên bản đồ** rồi chạm vào nền bản đồ hoặc một biểu tượng địa điểm. Bản đồ đặt mốc màu xanh và hiển thị vĩ độ, kinh độ. Bạn cũng có thể nhập tọa độ rồi nhấn **Dùng vị trí này**. Chọn điểm đến và phương tiện để tìm đường.

Khi GPS thất bại, bản đồ tự mở chế độ chọn mốc. Nếu đã chọn phương tiện, bản đồ tìm đường ngay sau khi bạn đặt mốc. Mốc được giữ cho các tuyến tiếp theo trong lần mở bản đồ hiện tại. Chọn **Đổi điểm xuất phát** để đặt mốc khác hoặc **Dùng lại GPS** để định vị lại.

Thời gian ước tính theo `t = d/v`. Khoảng cách `d` là chiều dài tuyến OSRM tính bằng km. Vận tốc giả định là 40 km/h cho ô tô, 15 km/h cho xe đạp và 5 km/h cho đi bộ. Bản đồ đổi giờ sang phút rồi làm tròn lên. Ước tính chưa tính tình trạng giao thông.

## Còn thiếu gì để chạy?

| Mục đích | Đã có trong thư mục dự án | Cần chuẩn bị |
| --- | --- | --- |
| Xem bản đồ Hà Nội | `hanoi_tourism_with_images.html` | Trình duyệt có kết nối Internet |
| Tạo bản đồ địa điểm thật | `data/hanoi_poi.geojson` | Môi trường Python như trên |
| Hiển thị ảnh địa điểm | 5 ảnh từ Wikimedia Commons cho cả 4 nhóm | Để thêm ảnh, bổ sung tên, đường dẫn và nguồn ảnh vào CSV |

## Chạy bản demo bốn điểm

Dùng `--input` để chọn dữ liệu mẫu và `--output` để lưu bản demo riêng.

```powershell
.\.venv\Scripts\python.exe main.py --input data/demo.geojson --output hanoi-demo.html
Start-Process .\hanoi-demo.html
```

## Định dạng dữ liệu và điều kiện lọc

Dữ liệu cần có hệ tọa độ (CRS) để chương trình chuyển sang WGS 84. Chương trình yêu cầu đủ bốn cột `addr_city`, `tourism`, `amenity`, `shop`. Mỗi điểm có thể để trống các thuộc tính phân loại không dùng. Hai cột tùy chọn `name` và `addr_street` (hoặc `addr_stree` trong shapefile) cung cấp tên và địa chỉ hiển thị.

Nếu bản đồ có nền nhưng thiếu điểm, kiểm tra hình học là `Point` có tọa độ, `addr_city` chứa đúng chuỗi `Hà Nội` (không phân biệt hoa thường), và điểm khớp ít nhất một điều kiện sau.

| Lớp bản đồ | Điều kiện |
| --- | --- |
| Văn hóa - Lịch sử | Bảo tàng, phòng trưng bày, tác phẩm nghệ thuật, di sản, tượng đài, đền, nơi thờ tự và trung tâm nghệ thuật |
| Vui chơi - Giải trí | Điểm tham quan, công viên, vườn thú, thủy cung, điểm dã ngoại, rạp phim, nhà hát, câu lạc bộ đêm, karaoke và casino |
| Mua sắm | Trung tâm thương mại, siêu thị và chợ chọn theo nhãn và tên, quà tặng, thủ công, một số cửa hàng ô mai và lụa |
| Lưu trú - Nghỉ dưỡng | Khách sạn, nhà khách, hostel, resort, motel, chalet và căn hộ có tên ghi homestay hoặc serviced apartment |

Xem `shopping_mask` và `MARKETS` trong [places.py](./places.py). Ví dụ, bản đồ giữ Vincom Mega Mall Royal City, Chợ Đồng Xuân và một số điểm bán đặc sản. Cửa hàng tiện lợi, tiệm tóc, tiệm sửa xe và cửa hàng quần áo thông thường không tự động được tính. Một số siêu thị nằm trong trung tâm thương mại đã có trên bản đồ được gộp theo địa điểm. Dữ liệu không có diện tích bán lẻ đồng nhất nên các tiêu chí này phản ánh phạm vi đề tài, không chứng minh quy mô hay mức độ nổi tiếng.

Khi dùng đầu vào khác, chương trình vẫn áp dụng điều kiện phân nhóm theo nhãn và tên. Hai lớp bổ sung, danh sách loại theo mã và yêu cầu mọi điểm phải có tên chỉ áp dụng cho dữ liệu mặc định. Một số điểm có thể bị bỏ sót do cách ghi địa chỉ, tên hoặc phạm vi tuyển chọn. Không suy rộng các tỷ lệ trên cho toàn bộ Hà Nội.

### Thêm ảnh tùy chọn

[Danh sách ảnh mặc định](./data/poi_images.csv) ghi nguồn từng ảnh. Khi chọn địa điểm có ảnh, bạn sẽ thấy chú thích, tác giả và giấy phép. Khi bổ sung ảnh, dùng `credit` cho chú thích và tác giả, `source_url` cho trang ảnh gốc và `license_url` cho liên kết giấy phép.

Tạo `data/hanoi_top_places_with_images.csv` với mã hóa UTF-8. Cột `name` phải khớp tên địa điểm. Đường dẫn ảnh tính từ thư mục chứa CSV. Ví dụ dưới đây dùng một điểm trong bộ demo.

```csv
name,image_path
Bảo tàng mẫu,images/bao-tang.jpg
```

Đặt ảnh tại `data/images/bao-tang.jpg`, rồi tạo bản đồ có ảnh.

```powershell
.\.venv\Scripts\python.exe main.py --input data/demo.geojson --images data/hanoi_top_places_with_images.csv --output hanoi-anh.html
```

Chương trình nhúng ảnh JPEG, PNG hoặc WebP vào HTML. Nếu đường dẫn ảnh không tồn tại, điểm vẫn hiển thị. Để dùng ảnh với dữ liệu thật, bỏ `--input data/demo.geojson` và điền tên địa điểm tương ứng từ dữ liệu HOT vào CSV.
