/* AeroPress Brew Timer — Project Overview & Demo Site interactivity.
 * Plain JS, zero dependencies:
 *   1. Light / dark theme switcher (persisted in localStorage)
 *   2. Chapter 01 interactive 3-minute recipe timeline
 *   3. Chapter 03 pixel-accurate 128x64 OLED firmware preview mirroring firmware/ui.py & timer.py
 */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };

  // =========================================================================
  // 1. Theme toggle
  // =========================================================================
  var themeBtn = $('themeBtn');
  var root = document.documentElement;
  var mqLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)');

  function currentTheme() {
    var explicit = root.getAttribute('data-theme');
    if (explicit === 'light' || explicit === 'dark') return explicit;
    return mqLight && mqLight.matches ? 'light' : 'dark';
  }

  function applyTheme(theme, persist) {
    if (theme) root.setAttribute('data-theme', theme);
    var active = currentTheme();
    if (themeBtn) {
      themeBtn.textContent = active === 'dark' ? '☀️' : '🌙';
      themeBtn.setAttribute('aria-label', active === 'dark' ? 'Switch to latte light theme' : 'Switch to espresso dark theme');
      themeBtn.title = active === 'dark' ? 'Switch to light theme' : 'Switch to dark theme';
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', active === 'dark' ? '#170f0b' : '#f4ebdc');
    if (persist) {
      try { localStorage.setItem('aero.site.theme', active); } catch (e) {}
    }
  }

  try {
    var savedTheme = localStorage.getItem('aero.site.theme');
    if (savedTheme === 'light' || savedTheme === 'dark') applyTheme(savedTheme, false);
    else applyTheme(null, false);
  } catch (e) {
    applyTheme(null, false);
  }

  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      applyTheme(currentTheme() === 'dark' ? 'light' : 'dark', true);
    });
  }
  if (mqLight && mqLight.addEventListener) {
    mqLight.addEventListener('change', function () {
      if (!root.getAttribute('data-theme')) applyTheme(null, false);
    });
  }

  // =========================================================================
  // 2. Scroll-spy for top nav links
  // =========================================================================
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.site-nav a'));
  var chapters = navLinks
    .map(function (a) { return document.querySelector(a.getAttribute('href')); })
    .filter(Boolean);

  if ('IntersectionObserver' in window && chapters.length) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        navLinks.forEach(function (a) {
          a.classList.toggle('is-current', a.getAttribute('href') === '#' + entry.target.id);
        });
      });
    }, { rootMargin: '-25% 0px -60% 0px' });
    chapters.forEach(function (sec) { observer.observe(sec); });
  }

  // =========================================================================
  // 3. Chapter 01 — Interactive 3:00 recipe timeline
  // =========================================================================
  var STEPS = [
    {
      id: 'pour',
      name: 'Pour',
      start: 0,
      end: 10,
      color: 'var(--c-pour)',
      desc: 'Pour in all 200 g, quickly.'
    },
    {
      id: 'cap',
      name: 'Cap it',
      start: 10,
      end: 15,
      color: 'var(--c-cap)',
      desc: 'Plunger in ~1 cm to stop the drips.'
    },
    {
      id: 'steep',
      name: 'Steep',
      start: 15,
      end: 120,
      color: 'var(--c-steep)',
      desc: 'Hands off.'
    },
    {
      id: 'swirl',
      name: 'Swirl',
      start: 120,
      end: 130,
      color: 'var(--c-swirl)',
      desc: 'Swirl gently.'
    },
    {
      id: 'settle',
      name: 'Settle',
      start: 130,
      end: 150,
      color: 'var(--c-settle)',
      desc: 'Let the bed settle.'
    },
    {
      id: 'press',
      name: 'Press',
      start: 150,
      end: 180,
      color: 'var(--c-press)',
      desc: 'Press gently, all the way down.'
    }
  ];
  var TOTAL_S = 180;

  function mmss(sec) {
    sec = Math.max(0, Math.floor(sec));
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }

  var recipeBar = $('recipeBar');
  var recipeList = $('recipeList');
  var recipeDetail = $('recipeDetail');
  var detailName = $('detailName');
  var detailTime = $('detailTime');
  var detailDo = $('detailDo');

  if (recipeBar && recipeList) {
    var segButtons = [];
    var listButtons = [];

    function selectStep(index) {
      var st = STEPS[index];
      if (!st) return;
      segButtons.forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === index)); });
      listButtons.forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === index)); });
      recipeDetail.style.setProperty('--seg-active', st.color);
      detailName.textContent = st.name;
      detailTime.textContent = mmss(st.start) + ' – ' + mmss(st.end) + ' · ' + (st.end - st.start) + ' s';
      detailDo.textContent = st.desc;
    }

    STEPS.forEach(function (st, i) {
      var seg = document.createElement('button');
      seg.type = 'button';
      seg.className = 'recipe-seg';
      seg.style.flex = String(st.end - st.start);
      seg.style.setProperty('--seg-color', st.color);
      seg.setAttribute('aria-label', st.name + ', ' + mmss(st.start) + ' to ' + mmss(st.end));
      seg.title = st.name + ' (' + mmss(st.start) + ' – ' + mmss(st.end) + ')';
      seg.addEventListener('click', function () { selectStep(i); });
      seg.addEventListener('mouseenter', function () { selectStep(i); });
      recipeBar.appendChild(seg);
      segButtons.push(seg);

      var li = document.createElement('li');
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.innerHTML =
        '<span class="recipe-dot" style="background:' + st.color + '"></span>' +
        '<span>' + st.name + '</span>' +
        '<span class="recipe-list__time">' + mmss(st.start) + '</span>';
      btn.addEventListener('click', function () { selectStep(i); });
      li.appendChild(btn);
      recipeList.appendChild(li);
      listButtons.push(btn);
    });

    selectStep(0);
  }

  // =========================================================================
  // 4. Chapter 03 — Pixel-accurate 128x64 OLED firmware preview
  //    Mirrors firmware/timer.py, firmware/ui.py, and firmware/main.py
  // =========================================================================
  var canvas = $('oledCanvas');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');

  // Compact 5x7 bitmap font (columns of 7 vertical bits, LSB at top)
  // Rendered inside an 8x8 cell like MicroPython's framebuf built-in font.
  var FONT = {
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00],
    '!': [0x00, 0x00, 0x5f, 0x00, 0x00],
    '-': [0x08, 0x08, 0x08, 0x08, 0x08],
    '.': [0x00, 0x60, 0x60, 0x00, 0x00],
    ':': [0x00, 0x36, 0x36, 0x00, 0x00],
    '~': [0x08, 0x04, 0x08, 0x10, 0x08],
    '0': [0x3e, 0x51, 0x49, 0x45, 0x3e],
    '1': [0x00, 0x42, 0x7f, 0x40, 0x00],
    '2': [0x42, 0x61, 0x51, 0x49, 0x46],
    '3': [0x21, 0x41, 0x45, 0x4b, 0x31],
    '4': [0x18, 0x14, 0x12, 0x7f, 0x10],
    '5': [0x27, 0x45, 0x45, 0x45, 0x39],
    '6': [0x3c, 0x4a, 0x49, 0x49, 0x30],
    '7': [0x01, 0x71, 0x09, 0x05, 0x03],
    '8': [0x36, 0x49, 0x49, 0x49, 0x36],
    '9': [0x06, 0x49, 0x49, 0x29, 0x1e],
    'A': [0x7e, 0x11, 0x11, 0x11, 0x7e],
    'B': [0x7f, 0x49, 0x49, 0x49, 0x36],
    'C': [0x3e, 0x41, 0x41, 0x41, 0x22],
    'D': [0x7f, 0x41, 0x41, 0x22, 0x1c],
    'E': [0x7f, 0x49, 0x49, 0x49, 0x41],
    'G': [0x3e, 0x41, 0x49, 0x49, 0x7a],
    'N': [0x7f, 0x04, 0x08, 0x10, 0x7f],
    'P': [0x7f, 0x09, 0x09, 0x09, 0x06],
    'S': [0x46, 0x49, 0x49, 0x49, 0x31],
    'U': [0x3f, 0x40, 0x40, 0x40, 0x3f],
    'a': [0x20, 0x54, 0x54, 0x54, 0x78],
    'b': [0x7f, 0x48, 0x44, 0x44, 0x38],
    'c': [0x38, 0x44, 0x44, 0x44, 0x20],
    'd': [0x38, 0x44, 0x44, 0x48, 0x7f],
    'e': [0x38, 0x54, 0x54, 0x54, 0x18],
    'g': [0x0c, 0x52, 0x52, 0x52, 0x3e],
    'h': [0x7f, 0x08, 0x04, 0x04, 0x78],
    'i': [0x00, 0x44, 0x7d, 0x40, 0x00],
    'j': [0x20, 0x40, 0x44, 0x3d, 0x00],
    'k': [0x7f, 0x10, 0x28, 0x44, 0x00],
    'l': [0x00, 0x41, 0x7f, 0x40, 0x00],
    'n': [0x7c, 0x08, 0x04, 0x04, 0x78],
    'o': [0x38, 0x44, 0x44, 0x44, 0x38],
    'p': [0x7c, 0x14, 0x14, 0x14, 0x08],
    'r': [0x7c, 0x08, 0x04, 0x04, 0x08],
    's': [0x48, 0x54, 0x54, 0x54, 0x20],
    't': [0x04, 0x3f, 0x44, 0x40, 0x20],
    'u': [0x3c, 0x40, 0x40, 0x20, 0x7c],
    'w': [0x3c, 0x40, 0x30, 0x40, 0x3c],
    'x': [0x44, 0x28, 0x10, 0x28, 0x44],
    'y': [0x0c, 0x50, 0x50, 0x50, 0x3c]
  };

  var OLED_W = 128;
  var OLED_H = 64;
  var OLED_BG = '#05080b';
  var OLED_PX = '#dff5ff';

  function drawText(str, x, y, scale) {
    scale = scale || 1;
    ctx.fillStyle = OLED_PX;
    for (var i = 0; i < str.length; i++) {
      var glyph = FONT[str[i]] || FONT[' '];
      var gx = x + i * 8 * scale;
      for (var col = 0; col < 5; col++) {
        var bits = glyph[col];
        for (var row = 0; row < 7; row++) {
          if (bits & (1 << row)) {
            ctx.fillRect(gx + (col + 1) * scale, y + row * scale, scale, scale);
          }
        }
      }
    }
  }

  function centerText(str, y, scale) {
    scale = scale || 1;
    var x = Math.max(0, Math.floor((OLED_W - str.length * 8 * scale) / 2));
    drawText(str, x, y, scale);
  }

  // Exact sound sequences from firmware/main.py
  var STEP_CHIME = [[1319, 90], [0, 70], [1319, 160]];
  var SOUNDS = {
    count: [[880, 60]],
    start: STEP_CHIME,
    step: STEP_CHIME,
    tick: [[880, 35]],
    done: [[784, 140], [988, 140], [1175, 140], [1568, 400]],
    pause: [[659, 80]],
    resume: [[988, 80]],
    reset: [[988, 60], [0, 30], [659, 120]]
  };

  var soundOn = true;
  var audioCtx = null;

  function playNotes(notes) {
    if (!notes || !notes.length) return;
    if (!soundOn) return;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!audioCtx) audioCtx = new AC();
    if (audioCtx.state === 'suspended') audioCtx.resume();

    var t = audioCtx.currentTime + 0.01;
    notes.forEach(function (pair) {
      var freq = pair[0];
      var ms = pair[1];
      if (freq > 0) {
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        osc.type = 'square';
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0.0001, t);
        gain.gain.linearRampToValueAtTime(0.055, t + 0.005);
        gain.gain.linearRampToValueAtTime(0.0001, t + ms / 1000);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t);
        osc.stop(t + ms / 1000 + 0.01);
      }
      t += ms / 1000;
    });
  }

  // Brew state machine mirroring firmware/timer.py
  var MARKS_MS = STEPS.slice(1).map(function (s) { return s.start * 1000; });
  var TOTAL_MS = TOTAL_S * 1000;
  var sim = {
    state: 'idle',    // idle | countdown | running | paused | done
    elapsedMs: 0,
    cdMs: 0,
    count: 3,
    step: -1,
    lastSec: -1,
    speed: 1,
    lastKey: ''
  };

  function stepAtMs(e) {
    for (var i = 0; i < STEPS.length; i++) {
      if (e < STEPS[i].end * 1000) return i;
    }
    return STEPS.length - 1;
  }

  function view() {
    var e = Math.min(sim.elapsedMs, TOTAL_MS);
    var v = { state: sim.state, elapsed: e, total: TOTAL_MS, count: sim.count };
    if (sim.state === 'running' || sim.state === 'paused') {
      var idx = stepAtMs(e);
      var st = STEPS[idx];
      v.step = idx;
      v.name = st.name;
      v.left_s = Math.floor((st.end * 1000 - e + 999) / 1000);
      v.next = idx + 1 < STEPS.length ? STEPS[idx + 1].name : 'Enjoy';
      if (idx === 0) {
        var g = Math.round(((e - st.start * 1000) / ((st.end - st.start) * 1000) * 200) / 5) * 5;
        v.pour_g = Math.min(200, Math.max(0, g));
      }
    }
    return v;
  }

  function drawOLED(v) {
    ctx.fillStyle = OLED_BG;
    ctx.fillRect(0, 0, OLED_W, OLED_H);

    if (v.state === 'idle') {
      centerText('AeroPress 11g', 0, 1);
      centerText(mmss(v.total / 1000), 14, 4);
      centerText('Press to start', 54, 1);
    } else if (v.state === 'countdown') {
      centerText('Grab the kettle', 0, 1);
      centerText(String(v.count), 14, 4);
      centerText('Press: go now', 54, 1);
    } else if (v.state === 'running' || v.state === 'paused') {
      drawText(v.name, 0, 0, 2);
      var totalStr = mmss(v.elapsed / 1000);
      drawText(totalStr, OLED_W - totalStr.length * 8, 4, 1);
      centerText(mmss(v.left_s), 19, 3);

      // Progress bar with step-boundary notches (y=46, h=6)
      ctx.fillStyle = OLED_PX;
      ctx.fillRect(0, 46, OLED_W, 1);
      ctx.fillRect(0, 51, OLED_W, 1);
      ctx.fillRect(0, 46, 1, 6);
      ctx.fillRect(OLED_W - 1, 46, 1, 6);
      var fillW = Math.floor(((OLED_W - 2) * v.elapsed) / v.total);
      if (fillW > 0) ctx.fillRect(1, 47, fillW, 4);
      MARKS_MS.forEach(function (m) {
        var mx = 1 + Math.floor(((OLED_W - 2) * m) / v.total);
        ctx.fillRect(mx, 44, 1, 2);
      });

      var line = v.state === 'paused'
        ? 'PAUSED - press'
        : v.pour_g !== undefined
          ? 'Pour to ~' + v.pour_g + ' g'
          : 'Next: ' + v.next;
      centerText(line, 56, 1);
    } else {
      centerText('Enjoy!', 4, 2);
      centerText('Brewed in ' + mmss(v.total / 1000), 30, 1);
      centerText('Press to brew', 54, 1);
    }
  }

  function renderIfChanged() {
    var v = view();
    var key = [v.state, v.count, v.step, v.left_s, Math.floor(v.elapsed / 1000), v.pour_g].join('|');
    if (key !== sim.lastKey) {
      sim.lastKey = key;
      drawOLED(v);
    }
  }

  function shortPress() {
    if (sim.state === 'idle' || sim.state === 'done') {
      sim.state = 'countdown';
      sim.elapsedMs = 0;
      sim.cdMs = 0;
      sim.count = 3;
      sim.step = -1;
      sim.lastSec = -1;
      playNotes(SOUNDS.count);
    } else if (sim.state === 'countdown') {
      sim.state = 'running';
      sim.elapsedMs = 0;
      sim.step = 0;
      sim.lastSec = 0;
      playNotes(SOUNDS.start);
    } else if (sim.state === 'running') {
      sim.state = 'paused';
      playNotes(SOUNDS.pause);
    } else if (sim.state === 'paused') {
      sim.state = 'running';
      playNotes(SOUNDS.resume);
    }
    renderIfChanged();
  }

  function longPress() {
    if (sim.state === 'idle') return;
    sim.state = 'idle';
    sim.elapsedMs = 0;
    sim.cdMs = 0;
    sim.count = 3;
    sim.step = -1;
    sim.lastSec = -1;
    playNotes(SOUNDS.reset);
    renderIfChanged();
  }

  var pressBtn = $('oledPress');
  var holdBtn = $('oledHold');
  var soundBtn = $('oledSound');
  var speedGroup = $('oledSpeed');

  if (pressBtn) pressBtn.addEventListener('click', shortPress);
  if (holdBtn) holdBtn.addEventListener('click', longPress);
  if (soundBtn) {
    soundBtn.addEventListener('click', function () {
      soundOn = !soundOn;
      soundBtn.setAttribute('aria-pressed', String(soundOn));
      soundBtn.textContent = soundOn ? 'Buzzer: On' : 'Buzzer: Muted';
      if (soundOn) playNotes(SOUNDS.tick);
    });
  }
  if (speedGroup) {
    speedGroup.addEventListener('click', function (ev) {
      var btn = ev.target.closest('button[data-speed]');
      if (!btn) return;
      sim.speed = Number(btn.getAttribute('data-speed')) || 1;
      speedGroup.querySelectorAll('button').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b === btn));
      });
    });
  }

  var lastTs = performance.now();
  function tick(ts) {
    var dtMs = Math.min(200, ts - lastTs);
    lastTs = ts;

    if (sim.state === 'countdown') {
      sim.cdMs += dtMs * sim.speed;
      if (sim.cdMs >= 3000) {
        sim.state = 'running';
        sim.elapsedMs = 0;
        sim.step = 0;
        sim.lastSec = 0;
        playNotes(SOUNDS.start);
      } else {
        var n = 3 - Math.floor(sim.cdMs / 1000);
        if (n !== sim.count) {
          sim.count = n;
          playNotes(SOUNDS.count);
        }
      }
      renderIfChanged();
    } else if (sim.state === 'running') {
      sim.elapsedMs += dtMs * sim.speed;
      if (sim.elapsedMs >= TOTAL_MS) {
        sim.elapsedMs = TOTAL_MS;
        sim.state = 'done';
        playNotes(SOUNDS.done);
      } else {
        var idx = stepAtMs(sim.elapsedMs);
        if (idx !== sim.step) {
          sim.step = idx;
          playNotes(SOUNDS.step);
        }
        var sec = Math.floor(sim.elapsedMs / 1000);
        if (sec !== sim.lastSec) {
          sim.lastSec = sec;
          var st = STEPS[idx];
          var left = st.end * 1000 - sim.elapsedMs;
          if (left > 200 && left <= 3000 && st.end - st.start >= 10) {
            playNotes(SOUNDS.tick);
          }
        }
      }
      renderIfChanged();
    }

    requestAnimationFrame(tick);
  }

  renderIfChanged();
  requestAnimationFrame(tick);
})();
