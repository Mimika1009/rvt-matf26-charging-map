// The deployment script provides the current API address in the page URL.
const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];
const status = document.querySelector("#status");
const townInput = document.querySelector("#town");

const map = L.map("map").setView(SERBIA_CENTER, 7);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.featureGroup().addTo(map);

function display(value) {
  return value === null || value === undefined || String(value).trim() === ""
    ? "N/A" : String(value);
}

function verifiedText(value) {
  if (value === true) return "Da";
  if (value === false) return "Ne";
  return "N/A";
}

function popupFor(charger) {
  const popup = document.createElement("div");
  const title = document.createElement("strong");
  title.textContent = display(charger.title);
  popup.appendChild(title);

  const town = display(charger.townRaw) === "N/A" && charger.town === "beograd"
    ? "Beograd (prema poštanskom broju)" : display(charger.townRaw);
  const fields = [
    ["Adresa", display(charger.addressLine1)],
    ["Grad", town],
    ["Poštanski broj", display(charger.postcode)],
    ["Broj priključaka", display(charger.numberOfPoints)],
    ["Verifikovan", verifiedText(charger.isRecentlyVerified)],
    ["ID punjača", display(charger.chargerId)],
  ];
  for (const [label, value] of fields) {
    const line = document.createElement("div");
    line.textContent = `${label}: ${value}`;
    popup.appendChild(line);
  }
  return popup;
}

function markerColor(value) {
  if (value === true) return "#167347";
  if (value === false) return "#b45309";
  return "#64748b";
}

function showChargers(data) {
  markers.clearLayers();
  for (const charger of data.chargers) {
    L.circleMarker([charger.latitude, charger.longitude], {
      radius: 7,
      color: "#ffffff",
      weight: 2,
      fillColor: markerColor(charger.isRecentlyVerified),
      fillOpacity: 0.95,
    }).bindPopup(popupFor(charger)).addTo(markers);
  }

  if (markers.getLayers().length > 0) {
    map.fitBounds(markers.getBounds(), { padding: [30, 30], maxZoom: 14 });
  } else {
    map.setView(SERBIA_CENTER, 7);
  }
  status.textContent = `Prikazano ${markers.getLayers().length} punjača`;
}

let latestRequest = 0;
async function loadChargers(town) {
  if (!API_URL) return;
  const requestId = ++latestRequest;
  status.textContent = "Učitavanje...";
  try {
    const url = new URL(API_URL.replace(/\/$/, "") + "/chargers");
    if (town.trim()) {
      url.searchParams.set("town", town);
      } else {
      url.searchParams.set("all", "true");
    }
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (requestId === latestRequest) showChargers(data);
  } catch (error) {
    if (requestId === latestRequest) {
      status.textContent = `Greška pri učitavanju: ${error.message}. Prethodni prikaz je zadržan.`;
    }
  }
}

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  loadChargers(townInput.value);
});
document.querySelector("#all").addEventListener("click", () => {
  townInput.value = "";
  loadChargers("");
});

if (API_URL) {
  loadChargers(townInput.value);
} else {
  status.textContent = "Pokrenite npm run upload i otvorite ispisanu adresu.";
}
