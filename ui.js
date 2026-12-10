const modes = [
  {label: "Ô tô", speed: 40, server: "https://router.project-osrm.org"},
  {label: "Xe đạp", speed: 15, server: "https://routing.openstreetmap.de/routed-bike"},
  {label: "Đi bộ", speed: 5, server: "https://routing.openstreetmap.de/routed-foot"}
];
const byId = id => document.getElementById(id);
const panel = byId("place");
const status = byId("route-status");
const routeLayer = L.layerGroup().addTo(map);
let destination;
const lodgingBuffer = L.layerGroup().addTo(map);
let request;
let lastCall = 0;
const originForm = byId("origin-form");
let manualOrigin;
let selectedMode;
let originMarker;

function openOriginForm() {
  originForm.hidden = false;
  byId("origin-lat").focus();
}

locateControl.options.onLocationError = () => {
  byId("origin-hint").textContent = "GPS chưa xác định được vị trí. Nhập tọa độ hoặc chạm vào bản đồ.";
  openOriginForm();
};
map.on("click", event => {
  if (originForm.hidden) return;
  byId("origin-lat").value = event.latlng.lat.toFixed(6);
  byId("origin-lon").value = event.latlng.wrap().lng.toFixed(6);
});

function resumeRoute() {
  if (destination && selectedMode) findRoute(selectedMode.mode, selectedMode.button);
}

originForm.onsubmit = event => {
  event.preventDefault();
  manualOrigin = {latitude: byId("origin-lat").valueAsNumber, longitude: byId("origin-lon").valueAsNumber};
  const point = [manualOrigin.latitude, manualOrigin.longitude];
  if (originMarker) originMarker.remove();
  originMarker = L.circleMarker(point, {radius:7, color:"#fff", fillColor:"#15669c", fillOpacity:1})
    .bindTooltip("Điểm xuất phát đã nhập").addTo(map);
  originForm.hidden = true;
  byId("origin-actions").hidden = false;
  if (!selectedMode) map.panTo(point);
  resumeRoute();
};
byId("edit-origin").onclick = openOriginForm;
byId("use-gps").onclick = () => {
  manualOrigin = null;
  originMarker?.remove();
  originForm.hidden = true;
  byId("origin-actions").hidden = true;
  if (selectedMode) resumeRoute();
  else locateControl.start();
};
map.attributionControl.addAttribution('Định tuyến OSRM · <a href="https://www.openstreetmap.org/fixthemap">Sửa bản đồ</a>');

function clearRoute() {
  request?.abort();
  routeLayer.clearLayers();
  status.textContent = "";
  byId("directions").hidden = true;
  byId("directions").querySelector("ol").replaceChildren();
  for (const button of byId("modes").children) button.setAttribute("aria-pressed", "false");
}

function closePlace() {
  lodgingBuffer.clearLayers();
  clearRoute();
  selectedMode = null;
  originForm.hidden = true;
  destination = null;
  panel.hidden = true;
  byId("close-place").hidden = true;
  byId("guide").hidden = false;
}
byId("close-place").onclick = closePlace;
map.on("overlayremove", event => {
  if (event.name === destination?.category) closePlace();
});

function showPlace(name, category, street, lat, lon, photo, credit, sourceUrl, licenseUrl, nearby) {
  lodgingBuffer.clearLayers();
  const summary = byId("nearby-summary");
  summary.hidden = !nearby;
  if (nearby) {
    const circle = L.circle([lat, lon], {
      radius: 1000, color: "#d5a514", weight: 2, fillColor: "#ffdc65",
      fillOpacity: 0.24, interactive: false
    }).addTo(lodgingBuffer);
    summary.textContent = "Trong bán kính 1 km có " + nearby.culture +
      " điểm văn hóa và " + nearby.leisure + " điểm giải trí.";
    map.fitBounds(circle.getBounds(), {padding: [28, 28]});
  }
  clearRoute();
  selectedMode = null;
  originForm.hidden = true;
  destination = {lat, lon, category};
  panel.hidden = false;
  byId("guide").hidden = true;
  byId("close-place").hidden = false;
  byId("place-name").textContent = name;
  byId("category").textContent = category;
  byId("address").textContent = [street, "Hà Nội"].filter(Boolean).join(", ");
  const image = byId("photo");
  image.parentElement.hidden = !photo;
  if (photo) {
    image.src = photo;
    image.alt = name;
    const caption = image.nextElementSibling;
    caption.textContent = credit;
    for (const [label, url] of [["Nguồn ảnh", sourceUrl], ["Giấy phép", licenseUrl]]) {
      if (!/^https?:\/\//i.test(url)) continue;
      const link = document.createElement("a");
      link.href = url;
      link.textContent = label;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      caption.append(" · ", link);
    }
  } else {
    image.removeAttribute("src");
  }
}

function getPosition() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation || !window.isSecureContext) {
      reject(new Error("Hãy mở bản đồ qua HTTPS hoặc localhost để dùng GPS."));
      return;
    }
    navigator.geolocation.getCurrentPosition(resolve, error => reject(new Error(
      error.code === 1 ? "Hãy cho phép truy cập vị trí trong trình duyệt rồi chọn lại phương tiện."
                       : "Chưa lấy được vị trí. Hãy bật định vị rồi thử lại."
    )), {enableHighAccuracy: true, timeout: 15000, maximumAge: 30000});
  });
}

async function findRoute(mode, button) {
  clearRoute();
  selectedMode = {mode, button};
  const controller = new AbortController();
  request = controller;
  const {signal} = controller;
  const target = destination;
  button.setAttribute("aria-pressed", "true");
  status.textContent = "Đang lấy vị trí của bạn…";
  let timeout;
  try {
    let coords = manualOrigin;
    if (!coords) {
      try {
        coords = (await getPosition()).coords;
      } catch {
        if (signal.aborted) return;
        status.textContent = "Không lấy được vị trí hiện tại. Hãy chọn điểm xuất phát thủ công.";
        openOriginForm();
        return;
      }
    }
    if (signal.aborted) return;
    const origin = [coords.latitude, coords.longitude];
    if (!manualOrigin) {
      L.circleMarker(origin, {radius:7, color:"#fff", fillColor:"#15669c", fillOpacity:1})
        .bindTooltip("Vị trí của bạn").addTo(routeLayer);
    }
    status.textContent = "Đang tìm đường…";
    await new Promise(resolve => setTimeout(resolve, Math.max(0, lastCall + 1000 - Date.now())));
    if (signal.aborted) return;
    lastCall = Date.now();
    const coordinates = [coords.longitude, coords.latitude].join(",") + ";" + [target.lon, target.lat].join(",");
    timeout = setTimeout(() => controller.abort("timeout"), 20000);
    const response = await fetch(mode.server + "/route/v1/driving/" + coordinates +
      "?overview=full&geometries=geojson&steps=true", {signal});
    if (!response.ok && response.status !== 400) throw new Error("Dịch vụ định tuyến đang bận. Hãy thử lại.");
    const data = await response.json();
    const route = data.routes?.[0];
    if (signal.aborted) return;
    if (data.code !== "Ok" || !route) throw new Error("Không tìm được tuyến cho phương tiện này.");
    const line = L.geoJSON(route.geometry, {style:{color:"#14634a", weight:5, opacity:0.88}}).addTo(routeLayer);
    const km = route.distance / 1000;
    const minutes = Math.ceil(60 * km / mode.speed);
    status.textContent = mode.label + " · " + km.toLocaleString("vi-VN", {maximumFractionDigits:2}) +
      " km · Khoảng " + minutes + " phút (" + mode.speed + " km/h)";
    const directions = byId("directions");
    const turns = {left:"trái", right:"phải", straight:"thẳng", "slight left":"chếch trái",
      "slight right":"chếch phải", "sharp left":"gấp trái", "sharp right":"gấp phải", uturn:"quay đầu"};
    for (const leg of route.legs) {
      for (const step of leg.steps || []) {
        const maneuver = step.maneuver;
        let action = turns[maneuver.modifier] ? "Đi " + turns[maneuver.modifier] : "Đi tiếp";
        if (maneuver.type === "depart") action = "Xuất phát";
        if (maneuver.type === "arrive") action = "Đến điểm đích";
        if (maneuver.exit) action = "Ra khỏi vòng xuyến tại lối " + maneuver.exit;
        const item = document.createElement("li");
        item.textContent = [action, step.name, Math.round(step.distance) + " m"].filter(Boolean).join(" · ");
        directions.querySelector("ol").append(item);
      }
    }
    directions.hidden = !directions.querySelector("li");
    const card = panel.parentElement;
    const mobile = window.innerWidth <= 520;
    map.fitBounds(line.getBounds().extend(origin).extend([target.lat,target.lon]), {
      paddingTopLeft:[mobile ? 20 : card.offsetWidth + 35, 32],
      paddingBottomRight:[20, mobile ? card.offsetHeight + 36 : 32], maxZoom:17
    });
  } catch (error) {
    if (request !== controller || (signal.aborted && signal.reason !== "timeout")) return;
    status.textContent = signal.aborted ? "Dịch vụ phản hồi chậm. Hãy thử lại." :
      error instanceof TypeError ? "Không kết nối được với OSRM. Hãy kiểm tra mạng rồi thử lại." : error.message;
  } finally {
    clearTimeout(timeout);
  }
}

for (const mode of modes) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = mode.label;
  button.setAttribute("aria-pressed", "false");
  button.onclick = () => findRoute(mode, button);
  byId("modes").append(button);
}
