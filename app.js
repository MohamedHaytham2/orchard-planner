(function () {
  var state = { lang: 'en', row: 6, tree: 4, width: 60, length: 80, radius: 1.8, minKg: 20, maxKg: 35, base: 10, target: 1400, season: null };

  function i18n() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
    var attr = state.lang === 'ar' ? 'data-ar' : 'data-en';
    [].forEach.call(document.querySelectorAll('[data-en]'), function (el) { el.textContent = el.getAttribute(attr); });
    document.querySelectorAll('.lang button').forEach(function (b) { b.classList.toggle('on', b.dataset.lang === state.lang); });
    draw();
  }

  var svg = document.getElementById('plan');
  var gTrees = document.getElementById('trees');
  var rowGrip = document.querySelector('#rowHandle .grip');
  var treeGrip = document.querySelector('#treeHandle .grip');
  var rowLabel = document.getElementById('rowLabel');
  var treeLabel = document.getElementById('treeLabel');
  var GROUND = { x: 70, y: 46, w: 530, h: 360 };

  function draw() {
    var rows = Math.max(1, Math.floor(state.width / state.row));
    var perRow = Math.max(1, Math.floor(state.length / state.tree));
    var dy = GROUND.h / rows, dx = GROUND.w / perRow;
    var r = Math.max(2.2, Math.min(9, Math.min(dy, dx) * 0.26));
    var out = '';
    for (var i = 0; i < rows; i++) {
      for (var j = 0; j < perRow; j++) {
        out += '<circle class="tree' + (j === 0 ? ' row-start' : '') + '" cx="' + (GROUND.x + dx * (j + 0.5)).toFixed(1) +
               '" cy="' + (GROUND.y + dy * (i + 0.5)).toFixed(1) + '" r="' + r.toFixed(1) + '"></circle>';
      }
    }
    gTrees.innerHTML = out;
    rowGrip.setAttribute('cy', (GROUND.y + Math.min(GROUND.h, state.row * 12)).toFixed(1));
    treeGrip.setAttribute('cx', (GROUND.x + Math.min(GROUND.w, state.tree * 20)).toFixed(1));
    rowLabel.setAttribute('x', 41); rowLabel.textContent = state.row.toFixed(1) + (state.lang === 'ar' ? ' م' : ' m');
    treeLabel.setAttribute('x', (GROUND.x + Math.min(GROUND.w, state.tree * 20)).toFixed(1));
    treeLabel.textContent = state.tree.toFixed(1) + (state.lang === 'ar' ? ' م' : ' m');
  }

  function drag(handle, onMove) {
    var active = false;
    function down(e) { active = true; handle.setPointerCapture && handle.setPointerCapture(e.pointerId); e.preventDefault(); }
    function move(e) {
      if (!active) return;
      var pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
      var p = pt.matrixTransform(svg.getScreenCTM().inverse());
      onMove(p);
      draw();
    }
    function up() { if (!active) return; active = false; compute(); }
    handle.addEventListener('pointerdown', down);
    handle.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    handle.addEventListener('keydown', function (e) {
      var step = e.shiftKey ? 1 : 0.5;
      if (e.key === 'ArrowUp' || e.key === 'ArrowRight') { onMove(null, step); draw(); compute(); e.preventDefault(); }
      if (e.key === 'ArrowDown' || e.key === 'ArrowLeft') { onMove(null, -step); draw(); compute(); e.preventDefault(); }
    });
  }

  drag(document.getElementById('rowHandle'), function (p, step) {
    if (step) { state.row = Math.min(20, Math.max(2, state.row + step)); return; }
    var v = (p.y - GROUND.y) / 12;
    state.row = Math.min(20, Math.max(2, Math.round(v * 2) / 2));
  });
  drag(document.getElementById('treeHandle'), function (p, step) {
    if (step) { state.tree = Math.min(12, Math.max(1.5, state.tree + step)); return; }
    var v = (p.x - GROUND.x) / 20;
    state.tree = Math.min(12, Math.max(1.5, Math.round(v * 2) / 2));
  });

  // Numbers stay in Latin digits in both languages: the Arabic-Indic digits
  // in this serif fall apart at small sizes, and Latin digits match the rulers.
  var fmt = function (n) { return new Intl.NumberFormat('en-GB').format(n); };

  function paint(r) {
    document.getElementById('f-trees').textContent = fmt(r.trees);
    document.getElementById('f-grid').textContent = state.lang === 'ar'
      ? r.rows + ' صف في ' + r.per_row + ' شجرة'
      : r.rows + ' rows of ' + r.per_row;
    document.getElementById('f-tph').textContent = fmt(r.trees_per_hectare);
    document.getElementById('f-canopy').textContent = (r.canopy_cover * 100).toFixed(0) + '%';
    document.getElementById('f-yield').textContent = fmt(r.low_kg) + ' – ' + fmt(r.high_kg) + (state.lang === 'ar' ? ' كجم' : ' kg');
    document.getElementById('f-harvest').textContent = r.harvest_day
      ? (state.lang === 'ar' ? 'يوم ' + fmt(r.harvest_day) : 'day ' + fmt(r.harvest_day))
      : (state.lang === 'ar' ? 'ما بيوصلش' : 'not reached');
    document.getElementById('f-gdd').textContent = fmt(r.gdd_season) + ' GDD';
    curve(r);
  }

  function curve(r) {
    var path = document.getElementById('curvePath');
    var season = state.season || [];
    if (!season.length) return;
    var total = 0, pts = [], max = 0;
    season.forEach(function (t, i) { if (t > state.base) total += t - state.base; pts.push(total); max = Math.max(max, total); });
    var top = Math.max(max, state.target) || 1;
    var d = pts.map(function (v, i) {
      var x = (i / (pts.length - 1)) * 300;
      var y = 60 - (v / top) * 56;
      return (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1);
    }).join(' ');
    path.setAttribute('d', d);
    var ty = 60 - (state.target / top) * 56;
    var tl = document.getElementById('targetLine');
    tl.setAttribute('y1', ty.toFixed(1)); tl.setAttribute('y2', ty.toFixed(1));
    var m = document.getElementById('marker');
    if (r.harvest_day && pts[r.harvest_day - 1] !== undefined) {
      m.setAttribute('cx', (((r.harvest_day - 1) / (pts.length - 1)) * 300).toFixed(1));
      m.setAttribute('cy', (60 - (pts[r.harvest_day - 1] / top) * 56).toFixed(1));
      m.style.opacity = 1;
    } else { m.style.opacity = 0; }
  }

  function compute() {
    document.getElementById('f-trees').textContent = '…';
    fetch('/api/plan', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ width_m: state.width, length_m: state.length, row_spacing_m: state.row,
        tree_spacing_m: state.tree, mature_radius_m: state.radius, min_kg: state.minKg, max_kg: state.maxKg,
        daily_means: state.season, base_c: state.base, target_gdd: state.target })
    }).then(function (res) { return res.json(); }).then(paint)
      .catch(function () { document.getElementById('f-trees').textContent = '—'; });
  }

  document.querySelectorAll('.lang button').forEach(function (b) {
    b.addEventListener('click', function () { state.lang = b.dataset.lang; i18n(); compute(); });
  });

  fetch('/api/season').then(function (r) { return r.json(); }).then(function (res) {
    state.season = res.daily_means;
    draw(); compute();
  });
})();
