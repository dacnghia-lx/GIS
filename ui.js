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

const editOrigin = byId("edit-origin");
const originSummary = byId("origin-summary");
function setPicking(active) {
  originForm.hidden = !active;
  editOrigin.setAttribute("aria-expanded", String(active));
  editOrigin.textContent = active ? "Hủy chọn" :
    manualOrigin ? "Đổi điểm xuất phát" : "Chọn điểm xuất phát trên bản đồ";
  byId("use-gps").hidden = active || !manualOrigin;
  map.getContainer().style.cursor = active ? "crosshair" : "";
  if (active) editOrigin.scrollIntoView({block: "nearest"});
}

function openOriginForm(message = "") {
  clearRoute();
  locateControl.stop();
  byId("origin-hint").textContent = message +
    "Chạm vào bản đồ để đặt mốc ngay hoặc nhập tọa độ bên dưới.";
  setPicking(true);
}

locateControl.options.onLocationError = error => openOriginForm(locationMessage(error) + " ");

function pickOrigin(lat, lon) {
  byId("origin-lat").value = lat.toFixed(6);
  byId("origin-lon").value = lon.toFixed(6);
  originForm.requestSubmit();
}

map.on("click", event => {
  if (!originForm.hidden) pickOrigin(event.latlng.lat, event.latlng.wrap().lng);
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
  originSummary.textContent = "Mốc xuất phát · " + point.map(n => n.toFixed(6)).join(", ");
  originSummary.hidden = false;
  setPicking(false);
  if (!selectedMode) map.panTo(point);
  resumeRoute();
};
editOrigin.onclick = () => {
  if (originForm.hidden) openOriginForm();
  else {
    setPicking(false);
    selectedMode = null;
  }
};
byId("use-gps").onclick = () => {
  manualOrigin = null;
  originMarker?.remove();
  originSummary.hidden = true;
  originForm.reset();
  setPicking(false);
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
  setPicking(false);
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
  if (!originForm.hidden) return pickOrigin(lat, lon);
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
  setPicking(false);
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

function locationMessage(error) {
  if (!window.isSecureContext) return "Hãy mở bản đồ qua HTTPS hoặc localhost để định vị.";
  if (!navigator.geolocation) return "Trình duyệt không hỗ trợ định vị.";
  const reason = {
    1: "Trình duyệt hoặc hệ thống chặn quyền định vị (mã 1).",
    2: "Dịch vụ định vị không xác định được vị trí (mã 2).",
    3: "Đã hết thời gian chờ định vị (mã 3)."
  }[error.code] || "Không thể định vị.";
  return error.message ? reason + " " + error.message : reason;
}

async function getPosition(signal) {
  if (!window.isSecureContext || !navigator.geolocation) throw new Error();
  const locate = enableHighAccuracy => new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(resolve, reject, {
      enableHighAccuracy, timeout: enableHighAccuracy ? 15000 : 8000, maximumAge: 30000
    });
  });
  try {
    return await locate(true);
  } catch (error) {
    if (signal.aborted || ![2, 3].includes(error.code)) throw error;
    return locate(false);
  }
}

async function findRoute(mode, button) {
  if (!originForm.hidden) {
    selectedMode = {mode, button};
    for (const option of byId("modes").children) option.setAttribute("aria-pressed", String(option === button));
    byId("origin-hint").scrollIntoView({block: "nearest"});
    return;
  }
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
        coords = (await getPosition(signal)).coords;
      } catch (error) {
        if (signal.aborted) return;
        openOriginForm(locationMessage(error) + " ");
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
