# GIS Hà Nội

Dự án tạo bản đồ HTML từ dữ liệu địa điểm Hà Nội. Nhấn vào điểm để xem thông tin, ảnh nếu có và tìm đường từ vị trí của bạn.

## Bản đồ từ dữ liệu HOT

Mở [hanoi_tourism_with_images.html](./hanoi_tourism_with_images.html) để xem 1.652 địa điểm. Bốn lớp gồm Văn hóa - Lịch sử (7), Vui chơi - Giải trí (15), Mua sắm (1.262) và Lưu trú - Nghỉ dưỡng (368). Trình duyệt cần Internet để tải bản đồ nền, thư viện giao diện và tuyến đường.

[Bản GeoPackage toàn quốc](https://github.com/dacnghia-lx/GIS/raw/3729c317c61359491dad223d4e72799116e08699/data/hotosm_vnm_points_of_interest_osm_gpkg.zip) dùng dữ liệu OpenStreetMap ngày 01/12/2026, do HOT xuất ngày 03/12/2026. Trong 138.468 đối tượng có 94.794 đối tượng dạng điểm. [Tệp GeoJSON Hà Nội](./data/hanoi_poi.geojson) giữ 3.171 điểm có `addr_city` chứa đúng chuỗi `Hà Nội`. Trong số đó, 1.519 điểm nằm ngoài bốn nhóm nên chỉ có trong GeoJSON. Điểm thiếu tên thành phố hoặc ghi theo cách khác có thể bị bỏ sót.

Dữ liệu © OpenStreetMap contributors, giấy phép [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Bộ POI Việt Nam của HOT trên HDX](https://data.humdata.org/dataset/hotosm_vnm_points_of_interest).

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

Nếu GPS không lấy được vị trí (kể cả khi bạn từ chối cấp quyền), bản đồ mở mục **Nhập điểm xuất phát**. Điền vĩ độ và kinh độ hoặc nhấn vào bản đồ để điền tọa độ, rồi chọn **Dùng vị trí này**. Nếu đã chọn phương tiện, tuyến đường sẽ tự cập nhật. Điểm xuất phát này dùng được cho các tuyến tiếp theo trong lần mở bản đồ hiện tại. Chọn **Sửa điểm xuất phát** để đổi tọa độ hoặc **Dùng lại GPS** để định vị lại.

Thời gian ước tính theo `t = d/v`. Khoảng cách `d` là chiều dài tuyến OSRM tính bằng km. Vận tốc giả định là 30 km/h cho ô tô, 15 km/h cho xe đạp và 5 km/h cho đi bộ. Bản đồ đổi giờ sang phút rồi làm tròn lên. Ước tính chưa tính tình trạng giao thông.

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

Nếu bản đồ có nền nhưng thiếu điểm, kiểm tra hình học là `Point` có tọa độ, `addr_city` chứa đúng chuỗi `Hà Nội` (phân biệt hoa thường), và điểm khớp ít nhất một điều kiện sau.

| Lớp bản đồ | Điều kiện |
| --- | --- |
| Văn hóa - Lịch sử | `tourism` là `museum`, `artwork`, `heritage`, `monument`, `temple` hoặc `place_of_worship` |
| Vui chơi - Giải trí | `tourism` là `attraction`, `theme_park`, `zoo`, `park` hoặc `amenity` là `cinema`, `theatre` |
| Mua sắm | `shop` có giá trị khác chuỗi rỗng |
| Lưu trú - Nghỉ dưỡng | `tourism` là `hotel`, `guest_house`, `hostel` hoặc `resort` |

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
