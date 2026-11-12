(function () {
  var el = document.getElementById('coverage-map');
  if (!el) return;

  var ZONE = [
    [51.52657, -0.50437], [51.50794, -0.49925], [51.4931, -0.48074],
    [51.48206, -0.44883], [51.47482, -0.40352], [51.47137, -0.34482],
    [51.47023, -0.29005], [51.47139, -0.23922], [51.47487, -0.19233],
    [51.48065, -0.14937], [51.49436, -0.12512], [51.516, -0.11958],
    [51.54557, -0.13275], [51.58306, -0.16463], [51.61408, -0.20089],
    [51.63861, -0.24153], [51.65667, -0.28656], [51.66824, -0.33598],
    [51.66873, -0.37941], [51.65813, -0.41686], [51.63645, -0.44832],
    [51.60368, -0.47381], [51.57444, -0.49165], [51.54874, -0.50183]
  ];
  var MARKER = [51.56015, -0.41055];

  var loaded = false;

  function assetBase() {
    var b = el.getAttribute('data-asset-base') || 'assets/vendor/leaflet/';
    return b.charAt(b.length - 1) === '/' ? b : b + '/';
  }

  function init() {
    var base = assetBase();
    if (window.L && L.Icon && L.Icon.Default) {
      L.Icon.Default.mergeOptions({
        iconUrl: base + 'images/marker-icon.png',
        iconRetinaUrl: base + 'images/marker-icon-2x.png',
        shadowUrl: base + 'images/marker-shadow.png'
      });
    }
    var map = L.map(el, {
      scrollWheelZoom: false,
      attributionControl: true
    });
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);
    var poly = L.polygon(ZONE, {
      color: '#d71920',
      weight: 2,
      opacity: 0.9,
      fillColor: '#d71920',
      fillOpacity: 0.28
    }).addTo(map);
    L.marker(MARKER).addTo(map).bindTooltip('Ruislip', {
      permanent: true,
      direction: 'top',
      offset: [0, -36],
      className: 'map-label'
    });
    map.fitBounds(poly.getBounds(), { padding: [24, 24], maxZoom: 11 });
  }

  function load() {
    if (loaded) return;
    loaded = true;
    var base = assetBase();
    var link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = base + 'leaflet.css';
    document.head.appendChild(link);
    var s = document.createElement('script');
    s.src = base + 'leaflet.js';
    s.onload = init;
    document.body.appendChild(s);
  }

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      if (entries[0] && entries[0].isIntersecting) {
        io.disconnect();
        load();
      }
    }, { rootMargin: '240px' });
    io.observe(el);
  } else {
    load();
  }
})();
