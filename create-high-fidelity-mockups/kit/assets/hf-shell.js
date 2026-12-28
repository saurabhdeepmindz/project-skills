/* hf-shell.js - application frame and review helpers for high-fidelity mock-ups (illustrative, no backend).
   Reads window.HF_CONFIG (assets/hf-config.js, generated per IA from hf-ia.json) and the <body> attributes:
     data-nav="<menu id>"  data-sid="<screen id>"  data-wf="<wireframe file>"
     data-states="id:Label|id:Label:view|id:Label:view:modalId"   (first = default; view = the data-view shown)
   Exposes window.HF (alias window.AMS) and window.$ = id lookup. Pages may define window.onState(id, view). */
(function () {
  'use strict';
  var C = window.HF_CONFIG || {};
  var P = {
    dashboard: '<rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/>',
    inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5h13L22 12v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6z"/>',
    file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    plus: '<path d="M12 5v14M5 12h14"/>', check: '<path d="M20 6 9 17l-5-5"/>', x: '<path d="M18 6 6 18M6 6l12 12"/>',
    checkC: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>', alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
    alertC: '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>', info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', calendar: '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>', download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5M12 15V3"/>',
    upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5M12 3v12"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>', users: '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16 4a4 4 0 0 1 0 8M22 21a7 7 0 0 0-4-6.3"/>',
    bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
    swap: '<path d="m16 3 4 4-4 4M20 7H4M8 21l-4-4 4-4M4 17h16"/>', chart: '<path d="M3 3v18h18"/><path d="M8 17v-5M13 17V8M18 17v-9"/>',
    layers: '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>', key: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 9.8-9.8M17 6l3 3M14 9l2 2"/>',
    shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>', send: '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    help: '<circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>', eye: '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', ban: '<circle cx="12" cy="12" r="9"/><path d="m5.6 5.6 12.8 12.8"/>',
    activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>', audit: '<path d="M9 2h6v4H9z"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.3L3 16"/><path d="M3 12a9 9 0 0 1 15.5-6.3L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/>',
    logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>', menu: '<path d="M3 6h18M3 12h18M3 18h18"/>',
    chevD: '<path d="m6 9 6 6 6-6"/>', chevR: '<path d="m9 6 6 6-6 6"/>', chevL: '<path d="m15 6-6 6 6 6"/>', undo: '<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
    building: '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
    clip: '<path d="m21 11-9 9a6 6 0 0 1-8.5-8.5l9-9a4 4 0 0 1 5.7 5.7l-9 9a2 2 0 0 1-2.8-2.8l8.3-8.3"/>', star: '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
    flag: '<path d="M4 22V4M4 4h13l-2 4 2 4H4"/>', settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-2.9 1.2V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-2.9-1.2l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.7 1.7 0 0 0 3 15H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.2-2.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1A1.7 1.7 0 0 0 9 4.6V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 2.9 1.2l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0 1.2 2.9H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>'
  };
  function icon(n, cls) { return '<svg class="ic ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true">' + (P[n] || P.info) + '</svg>'; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function store(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } }
  function lstore(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  window.$ = function (id) { return document.getElementById(id); };

  // ---------- signed-in user, current workspace
  var USERS = C.users || {};
  var code = C.defaultUser || Object.keys(USERS)[0];
  var qm = /[?&]u=([^&#]+)/.exec(location.search);
  if (qm && USERS[qm[1]]) { code = qm[1]; store('hf-user', code); } else if (USERS[store('hf-user')]) code = store('hf-user');
  var ME = USERS[code] || {n: 'Demo user', d: '', roles: []}; ME.code = code; ME.ini = (ME.n || '').replace(/[^A-Z]/g, '').slice(0, 2);
  var WS = C.workspaces || {};
  var CUR = typeof C.current === 'function' ? C.current(ME) : (C.current || (C.ia || {}).role || ME.roles[0]);
  if (C.currentFrom) for (var i = 0; i < C.currentFrom.length; i++) if (ME.roles.indexOf(C.currentFrom[i]) >= 0) { CUR = C.currentFrom[i]; break; }

  // ---------- notifications (bell): {id, role, ic, tone, t: 'YYYY-MM-DDTHH:MM', title, body, href, unread, only}
  var NKEY = 'hf-notif-' + ((C.ia || {}).code || 'x');
  var over = {}; try { over = JSON.parse(lstore(NKEY) || '{}') || {}; } catch (e) { over = {}; }
  var NOTIFS = (C.notifications || []).filter(function (n) { return !n.only || ME.roles.indexOf(n.only) >= 0; })
    .sort(function (a, b) { return a.t < b.t ? 1 : -1; });
  function unread(n) { return Object.prototype.hasOwnProperty.call(over, n.id) ? !over[n.id] : !!n.unread; }
  function when(t) {
    var d = (t || '').slice(0, 10), hm = (t || '').slice(11, 16);
    if (d === C.today) return 'Today, ' + hm;
    var m = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return d ? (+d.slice(8, 10)) + '-' + m[+d.slice(5, 7) - 1] + ' ' + hm : '';
  }

  // ---------- states: "id:Label[:view[:modal]]"
  var bd = document.body.dataset;
  var STATES = (bd.states || '').split('|').filter(Boolean).map(function (x) { var p = x.split(':'); var dec = function (v) { try { return decodeURIComponent(v || ''); } catch (e) { return v || ''; } }; return {id: p[0], label: dec(p[1]) || p[0], view: p[2] || '', open: p[3] || ''}; });
  var curState = '';
  function views() { return [].slice.call(document.querySelectorAll('[data-view]')); }
  function state(id) {
    var st = STATES.filter(function (s) { return s.id === id; })[0] || STATES[0]; if (!st) return;
    var v = st.view || st.id, vs = views();
    if (vs.some(function (e) { return e.dataset.view === v; })) vs.forEach(function (e) { e.hidden = e.dataset.view !== v; });
    [].forEach.call(document.querySelectorAll('.scrim.open'), function (e) { e.classList.remove('open'); });
    if (st.open) open(st.open);
    curState = st.id;
    [].forEach.call(document.querySelectorAll('.proto .states button'), function (b) { b.classList.toggle('on', b.dataset.st === st.id); });
    if (location.hash.slice(1) !== st.id) history.replaceState(null, '', '#' + st.id);
    if (typeof window.onState === 'function') window.onState(st.id, v);
  }

  // ---------- overlays, toasts, validation
  function open(id) { var e = $(id); if (e) { e.classList.add('open'); var f = e.querySelector('input,select,textarea,button'); if (f) setTimeout(function () { f.focus(); }, 30); } }
  function close(id) { var e = $(id); if (e) e.classList.remove('open'); }
  function toast(tone, title, body) {
    var t = $('toasts'); if (!t) { t = document.createElement('div'); t.id = 'toasts'; t.className = 'toasts'; document.body.appendChild(t); }
    var d = document.createElement('div'); d.className = 'toast ' + (tone || ''); d.setAttribute('role', 'status');
    d.innerHTML = '<b>' + esc(title) + '</b>' + (body ? esc(body) : ''); t.appendChild(d); setTimeout(function () { d.remove(); }, 4200);
  }
  function validate(form) {
    var ok = true;
    [].forEach.call(form.querySelectorAll('[data-rule~=req]'), function (el) {
      var f = el.closest('.field'), bad = !String(el.value || '').trim();
      if (f) { f.classList.toggle('invalid', bad); var m = f.querySelector('.err span'); if (m) m.textContent = el.dataset.reqmsg || 'This is needed.'; }
      if (bad && ok) el.focus(); ok = ok && !bad;
    });
    if (!ok) toast('danger', 'Please complete the highlighted fields');
    return ok;
  }
  document.addEventListener('click', function (e) {
    var o = e.target.closest('[data-open]'); if (o) { e.preventDefault(); open(o.dataset.open); return; }
    var c = e.target.closest('[data-close]'); if (c) { e.preventDefault(); close(c.dataset.close); return; }
    if (e.target.classList && e.target.classList.contains('scrim')) e.target.classList.remove('open');
    var mb = e.target.closest('[data-menu]');
    [].forEach.call(document.querySelectorAll('.menu.open'), function (m) { if (!mb || m.id !== mb.dataset.menu) m.classList.remove('open'); });
    if (mb) { var m = $(mb.dataset.menu); if (m) m.classList.toggle('open'); }
    var st = e.target.closest('.proto .states button'); if (st) state(st.dataset.st);
    var ma = e.target.closest('[data-markread]'); if (ma) { NOTIFS.forEach(function (n) { over[n.id] = true; }); lstore(NKEY, JSON.stringify(over)); renderTop(); }
    if (e.target.closest('#openNav')) $('side').classList.toggle('open');
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') [].forEach.call(document.querySelectorAll('.scrim.open,.menu.open'), function (x) { x.classList.remove('open'); }); });

  // ---------- render
  function renderSide() {
    var s = $('side'); if (!s) return;
    var pr = C.product || {};
    var h = '<a class="brand" href="' + esc(C.home || '#') + '"><span class="logo">' + (pr.logoHtml || 'Client<br>logo') + '</span><span><b>' + esc(pr.name || 'Product') + '</b><small>' + esc(pr.sub || '') + '</small></span></a>';
    h += '<nav class="nav" aria-label="' + esc(CUR) + ' navigation"><div class="nav-label">' + esc(CUR) + '</div>';
    (C.nav || []).filter(function (n) { return !n.need || ME.roles.indexOf(n.need) >= 0; }).forEach(function (n) {
      h += '<a class="nav-item' + (n.id === bd.nav ? ' active" aria-current="page' : '') + '" href="' + esc(n.href) + '">' + icon(n.icon || 'file') + '<span>' + esc(n.label) + '</span>' + (n.badge ? '<span class="nav-badge">' + esc(n.badge) + '</span>' : '') + '</a>';
    });
    h += '</nav><div class="side-foot">' + esc(pr.footer || 'Illustrative data, no backend.') + '</div>';
    s.innerHTML = h;
  }
  function ctx(label, val, id, items) {
    return '<div class="menu-wrap"><button class="ctx hide-sm" type="button" data-menu="' + id + '"><small>' + esc(label) + '</small><b>' + esc(val) + icon('chevD', 'sm') + '</b></button>' +
      '<div class="menu" id="' + id + '" role="menu"><div class="mh">' + esc(label) + '</div>' + items.map(function (x) { return '<button type="button"' + (x === val ? ' class="sel"' : '') + '>' + esc(x) + '</button>'; }).join('') + '</div></div>';
  }
  function renderTop() {
    var t = $('topbar'); if (!t) return;
    var cx = C.context || {}, n = NOTIFS.filter(unread).length;
    var co = (cx.company || [])[0], fy = (cx.year || [])[0];
    var roles = ME.roles.filter(function (r) { return WS[r]; });
    var ws = roles.length > 1
      ? '<div class="menu-wrap"><button class="ctx" type="button" data-menu="wsMenu" title="Switch workspace (role)"><small>Workspace</small><b>' + icon('key', 'sm') + esc(CUR) + icon('chevD', 'sm') + '</b></button><div class="menu" id="wsMenu" role="menu"><div class="mh">Your roles</div>' +
        roles.map(function (r) { return r === CUR ? '<button class="sel" type="button">' + icon('check', 'sm') + '<span>' + esc(r) + '<small>' + esc(WS[r].note || '') + '</small></span></button>' : '<a href="' + esc(WS[r].href) + '"><span style="width:14px"></span><span>' + esc(r) + '<small>' + esc(WS[r].note || '') + '</small></span></a>'; }).join('') +
        '<hr><small style="padding:4px 10px 8px">The menu shows only the chosen role\'s items.</small></div></div>'
      : '<div class="ctx fixed" title="' + esc(ME.n) + ' has one role"><small>Workspace</small><b>' + icon('key', 'sm') + esc(CUR) + '</b></div>';
    var bell = '<div class="menu-wrap"><button class="bell" type="button" data-menu="nMenu" aria-label="Notifications, ' + n + ' unread">' + icon('bell') + (n ? '<span class="dot">' + n + '</span>' : '') + '</button>' +
      '<div class="menu notif" id="nMenu" role="menu"><div class="mh" style="display:flex;justify-content:space-between">Notifications<button type="button" data-markread style="width:auto;padding:0;color:var(--primary-600);font-size:12px">Mark all read</button></div>' +
      (NOTIFS.length ? NOTIFS.map(function (x) { return '<a class="n' + (unread(x) ? ' unread' : '') + '" href="' + esc(x.href || '#') + '"><span class="ico ' + (x.tone || '') + '" style="width:28px;height:28px">' + icon(x.ic || 'bell', 'sm') + '</span><span><b>' + esc(x.title) + '</b><span>' + esc(x.body || '') + '</span><small>' + when(x.t) + (x.role ? '<span class="tag">' + esc(x.role) + '</span>' : '') + '</small></span></a>'; }).join('') : '<div style="padding:10px">No notifications.</div>') + '</div></div>';
    var who = '<div class="menu-wrap"><button class="who" type="button" data-menu="uMenu"><span class="av">' + esc(ME.ini) + '</span><div><b>' + esc(ME.n) + '</b><small>' + esc(ME.d) + '</small></div>' + icon('chevD', 'sm') + '</button>' +
      '<div class="menu" id="uMenu" role="menu"><div class="mh">' + esc(ME.n) + ' · ' + esc(ME.code) + '</div>' + (ME.scope ? '<small style="padding:0 10px 6px">Data scope: ' + esc(ME.scope) + '</small>' : '') +
      ((C.links || {}).profile ? '<a href="' + esc(C.links.profile) + '">' + icon('user', 'sm') + 'My profile</a>' : '') +
      '<a href="' + esc((C.links || {}).signOut || '#') + '">' + icon('logout', 'sm') + 'Sign out</a></div></div>';
    t.innerHTML = '<button class="btn btn-text menu-btn" type="button" id="openNav" aria-label="Open menu">' + icon('menu') + '</button>' + bell +
      (co ? ctx('Company', co, 'coMenu', cx.company) : '') + (fy ? ctx('Financial year', fy, 'fyMenu', cx.year) : '') + ws + who;
  }
  function renderProto() {
    var p = $('proto'); if (!p) return;
    var ia = C.ia || {};
    p.innerHTML = '<b>High-fidelity review · ' + esc(ia.label || '') + ' · ' + esc(bd.sid || '') + '</b><span>Illustrative data, no backend.</span>' +
      '<a href="index.html">Screens &amp; open points</a>' + (ia.png ? '<a href="' + esc(ia.png) + '" target="_blank" rel="noopener">IA diagram</a>' : '') +
      (bd.wf ? '<a href="' + esc((ia.wireframes || 'wireframes/') + bd.wf) + '" target="_blank" rel="noopener">Wireframe</a>' : '') +
      (STATES.length > 1 ? '<span class="states" role="group" aria-label="Screen states">' + STATES.map(function (s, i) { return '<button type="button" data-st="' + esc(s.id) + '">' + (i + 1) + ' · ' + esc(s.label) + '</button>'; }).join('') + '</span>' : '');
  }
  function icons(root) { [].forEach.call((root || document).querySelectorAll('[data-icon]'), function (e) { if (e.dataset.iconDone) return; e.dataset.iconDone = 1; e.insertAdjacentHTML('afterbegin', icon(e.dataset.icon, e.dataset.iconCls || (e.tagName === 'SPAN' && !e.className ? '' : 'sm'))); }); }

  window.HF = window.AMS = {icon: icon, esc: esc, state: state, open: open, close: close, toast: toast, validate: validate, icons: icons,
    user: ME, workspace: CUR, notifications: NOTIFS, config: C, get current() { return curState; }};
  function boot() {
    renderSide(); renderTop(); renderProto(); icons();
    var h = location.hash.slice(1);
    state(STATES.some(function (s) { return s.id === h; }) ? h : (STATES[0] || {}).id);
    window.addEventListener('hashchange', function () { var x = location.hash.slice(1); if (x && x !== curState) state(x); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
