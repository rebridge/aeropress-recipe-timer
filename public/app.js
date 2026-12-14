/* AeroPress brew timer — James Hoffmann's "Ultimate AeroPress Technique".
 * Plain JS, no build step. Timing is derived from performance.now() so it
 * stays accurate even if the browser throttles a background tab. */
(function () {
  'use strict';

  // ---------- Recipe ----------
  var RECIPE = {
    dose: 11,
    water: 200,
    steps: [
      { id: 'pour',   name: 'Pour',   start: 0,   end: 10,  color: 'var(--c-pour)',
        do: 'Pour all 200 g in, quickly. Make sure every ground is wet.',
        pour: true },
      { id: 'cap',    name: 'Cap it', start: 10,  end: 15,  color: 'var(--c-cap)',
        do: 'Pop the plunger in ~1 cm to make a seal. No more drips.' },
      { id: 'steep',  name: 'Steep',  start: 15,  end: 120, color: 'var(--c-steep)',
        do: 'Hands off. Let it brew.' },
      { id: 'swirl',  name: 'Swirl',  start: 120, end: 130, color: 'var(--c-swirl)',
        do: 'Hold brewer and plunger together, give it a gentle swirl.' },
      { id: 'settle', name: 'Settle', start: 130, end: 150, color: 'var(--c-settle)',
        do: 'Let the coffee bed settle.' },
      { id: 'press',  name: 'Press',  start: 150, end: 180, color: 'var(--c-press)',
        do: 'Press gently and steadily, all the way down.' }
    ],
    prep: [
      'Boil water — use it right off the boil',
      'Grind 11 g, medium-fine (finer than pour-over)',
      'Paper filter in the cap (rinse optional)',
      'AeroPress standard way up, on your mug',
      'Coffee in, mug on scale, tare to zero'
    ]
  };
  var TOTAL = RECIPE.steps[RECIPE.steps.length - 1].end;

  // ---------- Elements ----------
  var $ = function (id) { return document.getElementById(id); };
  var el = {
    timer: $('timer'), stepName: $('stepName'), bigTime: $('bigTime'), smallTime: $('smallTime'),
    cueDo: $('cueDo'), cueNext: $('cueNext'), steps: $('steps'),
    mainBtn: $('mainBtn'), resetBtn: $('resetBtn'), soundBtn: $('soundBtn'),
    ringTrack: $('ringTrack'), ringFill: $('ringFill'), ringTicks: $('ringTicks'), ringDot: $('ringDot'),
    countdown: $('countdown'), countdownNum: $('countdownNum'),
    checklist: $('checklist'), prepCount: $('prepCount'), prep: $('prep')
  };

  // ---------- Settings ----------
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem('aero.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem('aero.' + k, JSON.stringify(v)); } catch (e) {} }
  };
  var soundOn = store.get('sound', true);

  // ---------- State ----------
  var state = 'idle';       // idle | countdown | running | paused | done
  var startedAt = 0;        // performance.now() at t=0 (adjusted for pauses)
  var pausedElapsed = 0;
  var startIdx = 0;         // step the next brew starts from (tap a step to change)
  var lastStepIdx = -1;
  var lastSecond = -1;
  var raf = 0;
  var countdownTimer = 0;

  // ---------- Helpers ----------
  function fmt(sec) {
    sec = Math.max(0, Math.ceil(sec - 1e-6));
    var m = Math.floor(sec / 60), s = sec % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  function fmtUp(sec) {
    sec = Math.max(0, Math.floor(sec));
    var m = Math.floor(sec / 60), s = sec % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  function stepAt(t) {
    for (var i = 0; i < RECIPE.steps.length; i++) if (t < RECIPE.steps[i].end) return i;
    return RECIPE.steps.length;
  }
  function elapsed() {
    if (state === 'running') return (performance.now() - startedAt) / 1000;
    if (state === 'paused') return pausedElapsed;
    if (state === 'done') return TOTAL;
    return RECIPE.steps[startIdx].start;
  }

  // ---------- Sound / haptics ----------
  var audioCtx = null;
  function unlockAudio() {
    if (!audioCtx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume();
  }
  function tone(freq, at, dur, vol) {
    var o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = 'sine'; o.frequency.value = freq;
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(vol, at + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    o.connect(g); g.connect(audioCtx.destination);
    o.start(at); o.stop(at + dur + 0.05);
  }
  // A little café counter bell.
  function chime(kind) {
    if (navigator.vibrate) navigator.vibrate(kind === 'done' ? [120, 80, 120, 80, 240] : kind === 'tick' ? 30 : [90, 60, 90]);
    if (!soundOn || !audioCtx) return;
    var t = audioCtx.currentTime + 0.01;
    if (kind === 'tick') { tone(880, t, 0.08, 0.08); return; }
    if (kind === 'done') {
      [784, 988, 1175, 1568].forEach(function (f, i) { tone(f, t + i * 0.14, 1.2, 0.22); });
      return;
    }
    tone(1318, t, 0.9, 0.25); tone(1975, t, 0.6, 0.08);
    tone(1318, t + 0.18, 0.9, 0.18);
  }

  // ---------- Wake lock (keep screen on while brewing) ----------
  var wakeLock = null;
  function lockScreen() {
    if (!('wakeLock' in navigator) || wakeLock) return;
    navigator.wakeLock.request('screen').then(function (l) {
      wakeLock = l;
      l.addEventListener('release', function () { wakeLock = null; });
    }).catch(function () {});
  }
  function unlockScreen() { if (wakeLock) { wakeLock.release().catch(function () {}); wakeLock = null; } }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible' && (state === 'running' || state === 'countdown')) lockScreen();
  });

  // ---------- Build ring ----------
  var SVGNS = 'http://www.w3.org/2000/svg';
  var R = 90, C = 2 * Math.PI * R, GAP = 1.6;
  var fills = [];
  function arc(parent, cls, color, startT, lenT) {
    var c = document.createElementNS(SVGNS, 'circle');
    c.setAttribute('cx', 100); c.setAttribute('cy', 100); c.setAttribute('r', R);
    c.setAttribute('class', cls);
    c.style.stroke = color;
    var len = Math.max(0, (lenT / TOTAL) * C - GAP);
    c.setAttribute('stroke-dasharray', len + ' ' + C);
    c.setAttribute('stroke-dashoffset', -((startT / TOTAL) * C + GAP / 2));
    parent.appendChild(c);
    return c;
  }
  RECIPE.steps.forEach(function (s) {
    arc(el.ringTrack, 'ring__track', s.color, s.start, s.end - s.start);
    fills.push(arc(el.ringFill, 'ring__fill', s.color, s.start, 0));
  });
  // Minute ticks
  for (var m = 0; m <= TOTAL; m += 30) {
    var a = (m / TOTAL) * 2 * Math.PI - Math.PI / 2;
    var major = m % 60 === 0;
    var r1 = 76, r2 = major ? 70 : 73;
    var ln = document.createElementNS(SVGNS, 'line');
    ln.setAttribute('x1', 100 + r1 * Math.cos(a)); ln.setAttribute('y1', 100 + r1 * Math.sin(a));
    ln.setAttribute('x2', 100 + r2 * Math.cos(a)); ln.setAttribute('y2', 100 + r2 * Math.sin(a));
    ln.setAttribute('class', 'ring__tick' + (major ? ' ring__tick--major' : ''));
    el.ringTicks.appendChild(ln);
  }

  // ---------- Build step list ----------
  var stepEls = RECIPE.steps.map(function (s, i) {
    var item = document.createElement('li');
    var li = document.createElement('button');
    li.type = 'button';
    li.className = 'step';
    li.style.setProperty('--step-color', s.color);
    li.addEventListener('click', function () { pickStart(i); });
    li.innerHTML =
      '<span class="step__time">' + fmtUp(s.start) + '</span>' +
      '<span class="step__name"></span>' +
      '<span class="step__bar"><span class="step__barfill"></span></span>';
    li.querySelector('.step__name').textContent = s.name;
    item.appendChild(li);
    el.steps.appendChild(item);
    return { li: li, bar: li.querySelector('.step__barfill') };
  });

  // ---------- Build prep checklist ----------
  var prepDone = store.get('prepDone', []);
  function renderPrepCount() {
    var n = el.checklist.querySelectorAll('input:checked').length;
    el.prepCount.textContent = n + '/' + RECIPE.prep.length;
    el.prepCount.classList.toggle('is-complete', n === RECIPE.prep.length);
  }
  RECIPE.prep.forEach(function (text, i) {
    var li = document.createElement('li');
    var label = document.createElement('label');
    var cb = document.createElement('input');
    cb.type = 'checkbox'; cb.checked = prepDone.indexOf(i) !== -1;
    cb.addEventListener('change', function () {
      var done = [];
      el.checklist.querySelectorAll('input').forEach(function (x, j) { if (x.checked) done.push(j); });
      store.set('prepDone', done);
      renderPrepCount();
      if (done.length === RECIPE.prep.length) setTimeout(function () { el.prep.open = false; }, 400);
    });
    var span = document.createElement('span'); span.textContent = text;
    label.appendChild(cb); label.appendChild(span); li.appendChild(label);
    el.checklist.appendChild(li);
  });
  renderPrepCount();
  if (store.get('prepOpen', true)) el.prep.open = true;
  el.prep.addEventListener('toggle', function () { store.set('prepOpen', el.prep.open); });

  // ---------- Render ----------
  function render() {
    var t = Math.min(elapsed(), TOTAL);
    var idx = stepAt(t);
    var step = RECIPE.steps[idx];

    // Ring
    RECIPE.steps.forEach(function (s, i) {
      var len = Math.min(Math.max(t - s.start, 0), s.end - s.start);
      var px = Math.max(0, (len / TOTAL) * C - (len >= s.end - s.start ? GAP : 0));
      fills[i].setAttribute('stroke-dasharray', px + ' ' + C);
      var frac = len / (s.end - s.start);
      stepEls[i].bar.style.transform = 'scaleX(' + frac + ')';
      stepEls[i].li.classList.toggle('is-active', i === idx && state !== 'idle' && state !== 'done');
      stepEls[i].li.classList.toggle('is-done', t >= s.end);
      stepEls[i].li.classList.toggle('is-start', i === startIdx && startIdx > 0 && state === 'idle');
      stepEls[i].li.disabled = state !== 'idle' && state !== 'done';
    });
    var ang = (t / TOTAL) * 2 * Math.PI - Math.PI / 2;
    el.ringDot.setAttribute('cx', 100 + R * Math.cos(ang));
    el.ringDot.setAttribute('cy', 100 + R * Math.sin(ang));

    el.timer.dataset.state = state;
    el.timer.dataset.step = step ? step.id : 'done';
    document.documentElement.style.setProperty('--now', step ? step.color : 'var(--c-done)');

    if ((state === 'idle' || state === 'countdown') && startIdx > 0) {
      var from = RECIPE.steps[startIdx];
      el.stepName.textContent = 'Start at ' + from.name;
      el.bigTime.textContent = fmtUp(TOTAL - from.start);
      el.smallTime.textContent = 'picking up at ' + fmtUp(from.start);
      el.cueDo.textContent = from.do;
      el.cueNext.textContent = 'Tap start right as you begin this step';
    } else if (state === 'idle' || state === 'countdown') {
      el.stepName.textContent = 'Ready';
      el.bigTime.textContent = fmtUp(TOTAL);
      el.smallTime.textContent = 'tap start, then pour';
      el.cueDo.textContent = 'Grounds in, scale tared, kettle hot.';
      el.cueNext.textContent = 'First up: pour ' + RECIPE.water + ' g · or tap a step to start there';
    } else if (state === 'done' || !step) {
      el.stepName.textContent = 'Enjoy';
      el.bigTime.textContent = '☕';
      el.smallTime.textContent = 'brewed in ' + fmtUp(TOTAL);
      el.cueDo.textContent = 'Too strong? Top up with a splash of hot water to taste.';
      el.cueNext.textContent = 'Rinse the AeroPress while it’s warm.';
    } else {
      el.stepName.textContent = step.name;
      el.bigTime.textContent = fmt(step.end - t);
      el.smallTime.textContent = fmtUp(t) + ' / ' + fmtUp(TOTAL) + (state === 'paused' ? ' · paused' : '');
      if (step.pour) {
        var g = Math.min(RECIPE.water, Math.round((t - step.start) / (step.end - step.start) * RECIPE.water / 5) * 5);
        el.cueDo.textContent = step.do;
        el.smallTime.textContent = 'aim for ~' + g + ' g · ' + fmtUp(t);
      } else {
        el.cueDo.textContent = step.do;
      }
      var next = RECIPE.steps[idx + 1];
      el.cueNext.textContent = next ? 'Next: ' + next.name.toLowerCase() + ' at ' + fmtUp(next.start) : 'Last step — finish at ' + fmtUp(TOTAL);
    }

    // Step change → chime
    if (state === 'running') {
      if (idx !== lastStepIdx) {
        if (lastStepIdx !== -1) chime(idx >= RECIPE.steps.length ? 'done' : 'step');
        lastStepIdx = idx;
        el.timer.classList.remove('flash'); void el.timer.offsetWidth; el.timer.classList.add('flash');
      }
      // Soft ticks for the last 3 seconds of a step
      var sec = Math.floor(t);
      if (sec !== lastSecond) {
        lastSecond = sec;
        var remain = step ? step.end - t : 0;
        if (step && remain <= 3.0 && remain > 0.2 && step.end - step.start >= 10) chime('tick');
      }
    }
  }

  function loop() {
    if (state === 'running' && elapsed() >= TOTAL) finish();
    render();
    if (state === 'running') raf = requestAnimationFrame(loop);
  }

  // ---------- Actions ----------
  function setMainBtn() {
    var label = { idle: startIdx > 0 ? 'Start at ' + RECIPE.steps[startIdx].name : 'Start brew', countdown: 'Starting…', running: 'Pause', paused: 'Resume', done: 'Brew again' }[state];
    el.mainBtn.textContent = label;
    el.mainBtn.classList.toggle('btn--pause', state === 'running');
    el.resetBtn.disabled = state === 'idle' && startIdx === 0;
  }

  // Tap a step (before brewing) to start the clock from there,
  // e.g. plunger already in → start at Steep.
  function pickStart(i) {
    if (state === 'done') reset();
    if (state !== 'idle') return;
    startIdx = i;
    setMainBtn(); render();
  }

  function beginCountdown() {
    if (startIdx > 0) {
      el.prep.open = false;
      startRun(RECIPE.steps[startIdx].start, true);
      chime('step');
      return;
    }
    state = 'countdown';
    setMainBtn(); render();
    el.prep.open = false;
    var n = 3;
    el.countdownNum.textContent = n;
    el.countdown.hidden = false;
    chime('tick');
    countdownTimer = setInterval(function () {
      n -= 1;
      if (n <= 0) { endCountdown(); return; }
      el.countdownNum.textContent = n;
      el.countdownNum.classList.remove('pop'); void el.countdownNum.offsetWidth; el.countdownNum.classList.add('pop');
      chime('tick');
    }, 1000);
  }
  function endCountdown() {
    clearInterval(countdownTimer);
    el.countdown.hidden = true;
    if (state !== 'countdown') return;
    startRun(0, true);
    chime('step');
  }
  function startRun(fromElapsed, fresh) {
    state = 'running';
    startedAt = performance.now() - fromElapsed * 1000;
    if (fresh) { lastStepIdx = stepAt(fromElapsed); lastSecond = -1; }
    setMainBtn();
    lockScreen();
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(loop);
  }
  function pause() {
    pausedElapsed = elapsed();
    state = 'paused';
    cancelAnimationFrame(raf);
    setMainBtn(); render();
  }
  function finish() {
    state = 'done';
    // Fresh checklist for the next brew
    store.set('prepDone', []);
    el.checklist.querySelectorAll('input').forEach(function (x) { x.checked = false; });
    renderPrepCount();
    chime('done');
    lastStepIdx = -1;
    unlockScreen();
    setMainBtn();
  }
  function reset() {
    clearInterval(countdownTimer);
    el.countdown.hidden = true;
    cancelAnimationFrame(raf);
    state = 'idle'; startIdx = 0; pausedElapsed = 0; lastStepIdx = -1; lastSecond = -1;
    unlockScreen();
    setMainBtn(); render();
  }

  el.mainBtn.addEventListener('click', function () {
    unlockAudio();
    if (state === 'idle') beginCountdown();
    else if (state === 'running') pause();
    else if (state === 'paused') startRun(pausedElapsed);
    else if (state === 'done') { reset(); beginCountdown(); }
  });
  el.resetBtn.addEventListener('click', reset);   // also clears a picked start step
  el.countdown.addEventListener('click', endCountdown);

  function renderSound() { el.soundBtn.setAttribute('aria-pressed', String(soundOn)); }
  el.soundBtn.addEventListener('click', function () {
    soundOn = !soundOn; store.set('sound', soundOn); renderSound();
    if (soundOn) { unlockAudio(); chime('tick'); }
  });
  renderSound();

  // Space bar = start/pause (handy on a laptop next to the kettle)
  document.addEventListener('keydown', function (e) {
    if (e.code === 'Space' && e.target === document.body) { e.preventDefault(); el.mainBtn.click(); }
  });

  setMainBtn();
  render();

  // ---------- Offline support ----------
  if ('serviceWorker' in navigator && window.isSecureContext) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
