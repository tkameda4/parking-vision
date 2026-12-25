const REFRESH_MS = 2000;
const map = document.querySelector('#parking-map');
const message = document.querySelector('#map-message');
const elements = new Map();
let previousStatuses = new Map();

function makePoints(polygon) { return polygon.map(([x, y]) => `${x},${y}`).join(' '); }

function drawMap(spots) {
  if (!elements.size) {
    map.insertAdjacentHTML('afterbegin', '<rect class="road" x="0" y="450" width="1700" height="500" rx="18"></rect><path class="lane" d="M 40 690 H 1660"></path>');
  }
  spots.forEach((spot) => {
    let item = elements.get(spot.id);
    const changed = previousStatuses.has(spot.id) && previousStatuses.get(spot.id) !== spot.status;
    if (!item) {
      map.insertAdjacentHTML('beforeend', `<g data-spot="${spot.id}"><polygon class="spot" points="${makePoints(spot.polygon)}" tabindex="0" aria-label="${spot.id}"></polygon><text class="spot-label" x="0" y="0">${spot.id}</text></g>`);
      const group = map.querySelector(`g[data-spot="${CSS.escape(spot.id)}"]`);
      item = { polygon: group.querySelector('polygon'), label: group.querySelector('text') };
      elements.set(spot.id, item);
    }
    const xs = spot.polygon.map(([x]) => x), ys = spot.polygon.map(([, y]) => y);
    item.label.setAttribute('x', (Math.min(...xs) + Math.max(...xs)) / 2);
    item.label.setAttribute('y', (Math.min(...ys) + Math.max(...ys)) / 2);
    item.polygon.classList.toggle('occupied', spot.status === 'occupied');
    if (changed) { item.polygon.classList.remove('changed'); void item.polygon.offsetWidth; item.polygon.classList.add('changed'); }
    item.polygon.setAttribute('aria-label', `${spot.id}: ${spot.status}`);
  });
  previousStatuses = new Map(spots.map((spot) => [spot.id, spot.status]));
}

function setConnection(online) {
  document.querySelector('#connection-dot').className = online ? 'online' : 'offline';
  document.querySelector('#connection-text').textContent = online ? 'Live' : 'Offline';
}

function formatTime(value) { return value ? new Date(value).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', second: '2-digit' }) : '—'; }

async function refresh() {
  try {
    const response = await fetch('/status', { cache: 'no-store' });
    if (!response.ok) throw new Error('Status unavailable');
    const data = await response.json();
    const occupied = data.total_spaces - data.open_spaces;
    document.querySelector('#open-count').textContent = data.open_spaces;
    document.querySelector('#occupied-count').textContent = occupied;
    document.querySelector('#total-count').textContent = data.total_spaces;
    document.querySelector('#updated-at').textContent = formatTime(data.updated_at);
    drawMap(data.spots || []);
    message.classList.add('hidden'); setConnection(true);
  } catch (error) { setConnection(false); if (!elements.size) message.textContent = 'Waiting for parking data…'; }
}

refresh();
setInterval(refresh, REFRESH_MS);
