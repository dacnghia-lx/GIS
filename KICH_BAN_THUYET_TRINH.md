# Kịch bản bảo vệ đồ án WebGIS du lịch Hà Nội

**Thời lượng dự kiến 8 phút**, gồm thao tác trên bản đồ. Đọc phần trích dẫn thành tiếng. Các dòng in nghiêng là hướng dẫn thao tác cho người trình bày.

**Tình huống xuyên suốt**. Một du khách ở Grand Plaza Hanoi muốn đi xem phim. Trong bán kính 1 km có những rạp nào? Từ khách sạn đi bộ đến rạp Lotte Cinema Thăng Long bao xa?

## Chuẩn bị trước giờ trình bày

1. Mở Terminal tại thư mục chứa `main.py`. Nếu máy chủ ở cổng 8000 đã chạy, chuyển sang bước 2. Nếu chưa, chạy lệnh sau và giữ Terminal mở.

   ```bash
   python3 -m http.server 8000 --bind 127.0.0.1
   ```

2. Mở [bản đồ trên localhost](http://127.0.0.1:8000/hanoi_tourism_with_images.html). Nhấn **Ctrl + Shift + R** nếu chưa thấy nút **Chọn điểm xuất phát trên bản đồ**. Tệp HTML đã có sẵn, nên không cần chạy lại `main.py` để demo.
3. Mở sẵn [dữ liệu Grand Plaza](data/hanoi_poi.geojson#L182), [luồng xử lý Python](main.py#L18), [phép tính vùng đệm](spatial_analysis.py#L6), [kết quả CSV](hanoi_tourism_with_images_buffer_1km.csv#L5) và [đoạn gọi OSRM](ui.js#L218). Trong trình soạn thảo, dùng **Ctrl + G** để đến số dòng nếu liên kết chỉ mở đầu tệp.
4. Thử trước phần 4 và 5. Lưu ảnh màn hình vòng vàng và tuyến đi bộ nếu có kết quả. Bản đồ nền, thư viện giao diện và dịch vụ tìm đường cần Internet. Tải lại trang để bắt đầu bài nói từ bản đồ tổng thể.

| Mốc dùng khi demo | Vĩ độ | Kinh độ | Dòng trong GeoJSON |
|---|---:|---:|---:|
| Grand Plaza Hanoi | 21.0074185 | 105.7968704 | [182](data/hanoi_poi.geojson#L182) |
| Lotte Cinema Thăng Long | 21.007102 | 105.7930253 | [185](data/hanoi_poi.geojson#L185) |
| Rạp CGV trên đường Trần Duy Hưng | 21.0066054 | 105.7953667 | [190](data/hanoi_poi.geojson#L190) |

## 1. Mở đầu và đặt bài toán · 0:00 đến 0:40

*Mở bản đồ toàn Hà Nội. Chưa chọn địa điểm.*

> Em kính chào thầy. Hôm nay em xin trình bày đồ án WebGIS hỗ trợ tra cứu địa điểm và tìm đường tại Hà Nội.
>
> Giả sử một du khách đang ở khách sạn Grand Plaza và muốn đi xem phim. Bạn ấy muốn biết trong vòng một cây số có những rạp nào, sau đó muốn chọn đường đi bộ đến một rạp cụ thể.
>
> Em dùng phân tích vùng đệm để trả lời câu hỏi thứ nhất. Với câu hỏi thứ hai, em dùng dịch vụ định tuyến OSRM. Em sẽ minh họa cả hai trên cùng một khu vực để thầy thấy sự khác biệt giữa khoảng cách thẳng và quãng đường phải đi.

## 2. Nguồn dữ liệu và công nghệ · 0:40 đến 2:00

*Mở [GeoJSON dòng 182](data/hanoi_poi.geojson#L182). Chỉ vào `tourism`, `addr_city` và `geometry.coordinates`.*

> Dữ liệu chính đến từ OpenStreetMap, do nhóm Humanitarian OpenStreetMap Team, viết tắt là HOT, xuất thành bộ dữ liệu địa điểm của Việt Nam. Bản trích xuất Hà Nội có 3.171 điểm. Bước trích xuất đã được thực hiện trước khi chạy chương trình.
>
> Thầy có thể thấy trong bản ghi này, thuộc tính tourism có giá trị hotel nên chương trình xếp Grand Plaza vào nhóm lưu trú. Phần geometry cho biết vị trí của khách sạn. Trong GeoJSON, kinh độ đứng trước vĩ độ.
>
> Em dùng GeoPandas để đọc dữ liệu, kiểm tra hình học, loại bản ghi trùng và phân nhóm theo nhãn. Em giữ 410 điểm gốc và bổ sung sáu địa danh. Nhiều bảo tàng, nhà hát và chợ được lưu dưới dạng vùng. Em lấy một điểm đại diện bên trong từng vùng được chọn, qua đó bổ sung 125 điểm. Bản đồ cuối cùng có 541 địa điểm.

*Mở [điều kiện mua sắm](places.py) và [một ví dụ điểm đại diện](data/hanoi_areas.geojson#L118).*

> Trước đây, chỉ cần có nhãn cửa hàng là cả tiệm tóc và tiệm sửa xe cũng có thể vào nhóm mua sắm. Em đã đối chiếu nhãn với tên để chọn trung tâm thương mại, một số chợ và siêu thị, cùng các điểm bán quà lưu niệm và đặc sản. Em cũng rà soát nơi lưu trú không tên, tên không khớp dịch vụ và các bản ghi nghi trùng. Đây là cách chọn theo mục tiêu du lịch. Dữ liệu không đủ để phân hạng cửa hàng theo diện tích.

*Chuyển sang [main.py, dòng 18 đến 22](main.py#L18). Chỉ lần lượt vào `read_groups`, `nearby_counts`, `build_map` và `to_csv`.*

> Đây là nơi em điều phối chương trình. Python chuẩn bị dữ liệu và tính trước số điểm gần từng cơ sở lưu trú. Pandas tổng hợp kết quả thành bảng CSV. Folium tạo tệp HTML và gắn kết quả vào từng điểm trên bản đồ.
>
> Khi người dùng mở tệp, Leaflet hiển thị bản đồ. JavaScript xử lý các lần nhấn và yêu cầu tìm đường. Máy chủ localhost chỉ phục vụ tệp cho trình duyệt.

## 3. Phân lớp và quan sát mật độ · 2:00 đến 3:00

*Mở **Phân tích 541 địa điểm**. Tắt rồi bật lớp **Mua sắm**. Nhấn một cụm có số để phóng to.*

> Hệ thống có 77 điểm văn hóa, 61 điểm giải trí, 74 điểm mua sắm và 329 cơ sở lưu trú. Em chia thành bốn lớp để người dùng chỉ hiện nhóm mình cần. Khi nhiều biểu tượng nằm gần nhau trên màn hình, MarkerCluster gom chúng lại. Phóng to bản đồ sẽ giúp mình chọn từng điểm.

*Bật **Mật độ địa điểm**. Tắt các lớp biểu tượng để nhìn rõ màu. Sau đó tắt lớp mật độ, bật lại **Lưu trú - Nghỉ dưỡng** và **Vui chơi - Giải trí**. Thu gọn bảng phân tích.*

> Lớp nhiệt tổng hợp cả 541 điểm với trọng số bằng nhau. Tắt các biểu tượng chỉ giúp nhìn lớp nhiệt rõ hơn, dữ liệu tính mật độ vẫn giữ nguyên. Cơ sở lưu trú chiếm khoảng 61% số điểm nên ảnh hưởng nhiều đến lớp nhiệt. Em chưa có số liệu lượt khách để kết luận nơi đó đông khách du lịch nhất.

## 4. Demo vùng đệm quanh Grand Plaza · 3:00 đến 5:10

### Tìm đúng khách sạn và kiểm tra kết quả

1. Nhấn **Chọn điểm xuất phát trên bản đồ**. Nhập vĩ độ `21.0074185`, kinh độ `105.7968704`. Nhấn **Dùng vị trí này**. Bản đồ chuyển tâm đến Grand Plaza và đặt chấm xanh. Mốc này cũng dùng cho phần tìm đường sau đó.
2. Phóng to quanh chấm xanh. Nếu thấy cụm có số, nhấn cụm để tách điểm. Nhấn **biểu tượng giường màu tím** tại chấm xanh. Kiểm tra tên **Khách sạn Grand Plaza Hanoi**. Nếu biểu tượng bị che, phóng to thêm hoặc nhấn phần đầu ghim tím.
3. Chỉ vào vòng vàng và dòng thống kê. Chưa nhấn nút phương tiện khi mốc xuất phát và khách sạn đang trùng nhau.

> Em đã đặt mốc tại Grand Plaza. Khi em chọn biểu tượng khách sạn, bản đồ hiện vòng tròn màu vàng bán kính 1 km. Trong bộ dữ liệu này, khách sạn có 0 điểm văn hóa và 3 điểm giải trí trong vòng đó.
>
> Đối chiếu tọa độ với dữ liệu gốc, ba điểm giải trí gồm rạp CGV cách khoảng 180 mét, Lotte Cinema Thăng Long cách 401 mét và Nhà hát Tuổi Trẻ 2 cách 615 mét đường chim bay. Như vậy có hai rạp phim trong ba điểm giải trí. Cửa hàng dù nằm trong vòng cũng không được cộng vào hai nhóm này.

### Giải thích phép tính và chứng minh bằng CSV

*Mở [spatial_analysis.py, dòng 6 đến 20](spatial_analysis.py#L6). Chỉ vào hai lệnh dưới đây.*

```python
metric = hotels.to_crs(32648)
pairs = rows.to_crs(32648).sindex.query(metric.geometry, predicate="dwithin", distance=1000)
```

> Dữ liệu ban đầu dùng kinh độ và vĩ độ theo đơn vị độ. Em chuyển cả hai tập điểm sang UTM múi 48 Bắc, mã EPSG 32648, để đo bằng mét tại Hà Nội.
>
> Với mỗi cơ sở lưu trú, em cần tìm những điểm cách nó tối đa 1.000 mét. Chỉ mục không gian giúp thu hẹp số điểm cần xét. Điều kiện dwithin giữ các cặp thỏa mãn khoảng cách, kể cả điểm đúng trên biên. Em đếm riêng từng nhóm và giữ cả những khách sạn có kết quả bằng 0.
>
> Vì mục tiêu là đếm điểm, em có thể truy vấn khoảng cách trực tiếp mà không cần lưu 329 đa giác vùng đệm. Khi người dùng nhấn vào khách sạn, Leaflet vẽ vòng tròn và hiển thị số liệu Python đã tính sẵn.

*Mở [CSV dòng 5](hanoi_tourism_with_images_buffer_1km.csv#L5). Chỉ ba cột cuối `culture = 0`, `leisure = 3`, `total = 3`. Nếu cần, mở [đoạn gắn số liệu](map_builder.py#L44) và [đoạn vẽ vòng](ui.js#L115).*

> Dòng Grand Plaza trong CSV khớp với kết quả trên màn hình. Tính trên cả 329 cơ sở lưu trú, có 302 cơ sở đạt ít nhất 5 điểm văn hóa hoặc giải trí trong bán kính 1 km, tương đương 91,79%. Có 11 cơ sở không có điểm nào thuộc hai nhóm này. Đây là kết quả trong phạm vi dữ liệu đã thu thập.

## 5. Demo tìm đường từ khách sạn đến rạp · 5:10 đến 7:10

1. Quay lại bản đồ. Giữ mốc xanh tại Grand Plaza. Kiểm tra nút đang ghi **Đổi điểm xuất phát**. Nếu còn thấy **Hủy chọn**, nhấn nút đó để thoát chế độ đặt mốc.
2. Từ khách sạn, nhìn sang trái và hơi chếch xuống dưới. Lotte là điểm giải trí cách khoảng 401 m, xa hơn CGV. Nhấn biểu tượng phim màu xanh dương. Kiểm tra tiêu đề **Lotte Cinema Thăng Long**. Nếu chọn nhầm CGV, nhấn điểm xa hơn về bên trái.
3. Vòng vàng biến mất khi chọn rạp. Chấm xanh vẫn là gốc hành trình. Nhấn **Đi bộ**. Khi có kết quả, mở **Chỉ dẫn từng chặng**. Đọc số kilomet và số phút thật trên màn hình.

> Bây giờ em giữ khách sạn làm điểm xuất phát và chọn rạp Lotte làm đích. Khi em nhấn Đi bộ, JavaScript lấy hai cặp tọa độ và gửi đến máy chủ OSRM dành cho người đi bộ. Vì em đã đặt mốc thủ công, trình duyệt không cần chờ GPS.
>
> OSRM là công cụ định tuyến trên mạng lưới giao thông. Dịch vụ trả về hình dạng tuyến đường, độ dài và chỉ dẫn từng chặng. Leaflet dùng dữ liệu hình học GeoJSON để vẽ tuyến màu xanh trên bản đồ.

*Chỉ vào quãng đường vừa hiện. So sánh với 401 m đường chim bay. Nếu muốn minh họa thêm, chuyển sang **Ô tô** và đợi phản hồi. Chỉ mô tả những khác biệt thực sự quan sát được.*

> Con số khoảng 401 mét lúc trước đo theo đường thẳng. Con số trên màn hình bây giờ đo dọc theo tuyến mà dịch vụ tìm được. Đường đi có thể phải vòng qua các tòa nhà hoặc đi theo lối sang đường. Vị trí đại diện của một địa điểm cũng có thể cách cổng vào thực tế.

*Mở [ui.js, dòng 218 đến 231](ui.js#L218). Chỉ vào `fetch`, `route.geometry`, `route.distance` và `Math.ceil`.*

> Trong phần này, em lập trình cách lấy tọa độ, chọn máy chủ theo phương tiện, gửi yêu cầu, đọc kết quả và hiển thị chỉ dẫn. Máy chủ OSRM thực hiện việc tìm tuyến.
>
> Em lấy độ dài tuyến theo mét, chia cho 1.000 để đổi sang kilomet, rồi tính số phút bằng 60 nhân quãng đường chia vận tốc và làm tròn lên. Em giả định đi bộ 5 km/h, xe đạp 15 km/h và ô tô 40 km/h. Đây là ước tính theo vận tốc cố định, chưa xét ùn tắc.

## 6. Kết luận · 7:10 đến 8:00

*Quay lại bản đồ có tuyến đường. Nếu dịch vụ chưa trả tuyến, chỉ vào dòng Grand Plaza trong CSV.*

> Quay lại tình huống đầu bài, khách ở Grand Plaza có hai rạp phim trong bán kính 1 km theo dữ liệu của em. Phân tích vùng đệm giúp sàng lọc những nơi ở gần. Dịch vụ định tuyến giúp người dùng quyết định đi đến một địa điểm cụ thể bằng cách nào.
>
> Một hạn chế là lớp điểm gốc lọc Hà Nội theo trường địa chỉ nên có thể bỏ sót những điểm thiếu tên thành phố. Em muốn cải thiện bằng cách kiểm tra vị trí theo ranh giới hành chính. Bước tiếp theo là phân tích vùng có thể đi bộ tới trong 15 phút để đánh giá khả năng tiếp cận theo mạng đường.
>
> Em xin kết thúc phần trình bày. Em cảm ơn thầy và xin nhận câu hỏi của thầy.

## Xử lý tình huống khi demo

| Tình huống | Thao tác và lời giải thích |
|---|---|
| GPS báo mã 3 | Chọn mốc thủ công. Nói “Trình duyệt đã hết thời gian chờ định vị. Em dùng tọa độ khách sạn để thầy có thể kiểm tra lại cùng một hành trình.” |
| Thầy muốn tự chọn một điểm | Giữ rạp làm đích. Nhấn **Đổi điểm xuất phát**, rồi chạm một vị trí trên đường. Nếu đã chọn phương tiện, bản đồ tự tìm lại tuyến. Nếu chưa, nhấn **Đi bộ**. |
| Nhấn vào rạp nhưng mốc xanh di chuyển | Khi đang chọn mốc, nhấn biểu tượng cũng đặt mốc. Nhập lại tọa độ Grand Plaza, nhấn **Dùng vị trí này** rồi mới chọn rạp. |
| OSRM chậm hoặc không có tuyến | Kiểm tra kết nối và hai đầu tuyến. Thử một mốc trên đường gần khách sạn. Nếu vẫn lỗi, dùng ảnh đã chụp và nói rõ đó là lần chạy trước. Không đọc số km giả định như kết quả thực tế. |
| Mất mạng, bản đồ không tải | Mở GeoJSON, mã Python và CSV trên máy. Đối chiếu dòng Grand Plaza. Giải thích kết quả đã tính sẵn và phần định tuyến cần kết nối mạng. |
| Thầy hỏi cách tạo lại kết quả | Trong môi trường đã cài [thư viện](requirements.txt), chạy `python3 main.py --output demo-bao-ve.html`. Chương trình tạo HTML và CSV cùng tên gốc, giữ nguyên bản đang trình bày. |

## Câu hỏi phản biện ngắn

**Vì sao chọn 1 km?** Đây là ngưỡng khảo sát của đồ án. Nếu đi được đúng 1 km với tốc độ 5 km/h thì mất 12 phút. Em chưa có cơ sở để coi 1 km là ngưỡng tối ưu cho mọi du khách.

**Nếu tăng bán kính lên 2 km thì sao?** Với cùng tập điểm, số điểm mỗi cơ sở chỉ có thể giữ nguyên hoặc tăng. Diện tích vòng tròn tăng bốn lần, nhưng địa điểm phân bố không đều. Em phải đổi ngưỡng trong Python, bán kính trong JavaScript, nhãn và tên CSV rồi tạo lại bản đồ.

**Vì sao không đếm các biểu tượng đang nhìn thấy trong vòng vàng?** Python đếm trên cả hai tập dữ liệu văn hóa và giải trí. Việc tắt lớp hay gom cụm chỉ thay đổi cách hiển thị.

**Em có tự viết Dijkstra hay A* không?** Em tích hợp API OSRM. Mã của em không triển khai hai thuật toán đó và không đủ để xác định thuật toán nội bộ của từng máy chủ.

**Tại sao URL có chữ driving khi chọn đi bộ?** Đoạn đường dẫn trong hàm `fetch` dùng chung. [Cấu hình đầu ui.js](ui.js#L1) đổi máy chủ theo phương tiện. Đi bộ dùng `routed-foot`, xe đạp dùng `routed-bike`, ô tô dùng `router.project-osrm.org`.

**Vì sao không dùng luôn thời gian OSRM trả về?** Phiên bản này dùng vận tốc giả định để minh họa công thức và cho người xem biết giả định đang áp dụng. Có thể so sánh với `route.duration` trong lần phát triển sau.

**Vì sao dùng GeoJSON và CSV thay cho PostGIS?** Dữ liệu hiện được xử lý theo đợt và chủ yếu dùng để tra cứu. GeoJSON giữ hình học cùng thuộc tính, CSV giúp kiểm tra số liệu. Khi cần nhiều người cập nhật đồng thời hoặc truy vấn dữ liệu lớn trên máy chủ, em sẽ cân nhắc PostGIS.

**Nguồn ảnh và nguồn dữ liệu ở đâu?** [README](README.md) ghi nguồn bộ HOT và cách trích xuất. [Tệp địa danh bổ sung](data/hanoi_landmarks.geojson) ghi nguồn từng điểm. [Danh sách ảnh](data/poi_images.csv) ghi tác giả, nguồn Wikimedia Commons và giấy phép của năm ảnh.
