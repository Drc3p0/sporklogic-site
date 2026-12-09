/* Home-page hero: a synthetic spectrum trace in the spirit of the frequency monitor.
   Not real audio; a sum of slow sines plus noise, with a 60 Hz-style harmonic comb,
   drawn as a scrolling bar spectrum. Pauses when off screen and under reduced motion. */
(function () {
  'use strict';
  var c = document.getElementById('field');
  if (!c) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ctx = c.getContext('2d');
  var W, H, dpr;
  var bins = 96;
  var vals = new Float32Array(bins);
  var target = new Float32Array(bins);
  var mouse = { x: -1, y: -1 };
  var t = 0;

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = c.clientWidth; H = c.clientHeight;
    c.width = W * dpr; c.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function model(i, t) {
    var f = i / bins;
    var base = Math.exp(-f * 3.2) * 0.55;                       // pink-ish rolloff
    var comb = Math.pow(Math.max(0, Math.cos(i * 0.9)), 18) * 0.45 * (1 - f);   // hum harmonics
    var wander = 0.18 * Math.sin(t * 0.0007 + i * 0.21) * Math.sin(t * 0.00031 + i * 0.07);
    var burst = Math.exp(-Math.pow((f - (0.5 + 0.35 * Math.sin(t * 0.00022))) * 9, 2)) * 0.35 * (0.5 + 0.5 * Math.sin(t * 0.0021));
    var noise = (Math.random() - 0.5) * 0.08;
    var m = 0;
    if (mouse.x >= 0) {
      var mf = mouse.x / W;
      m = Math.exp(-Math.pow((f - mf) * 10, 2)) * 0.5 * (1 - mouse.y / H);
    }
    return Math.max(0.02, Math.min(1, base + comb + wander + burst + noise + m));
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    var gap = 3;
    var bw = (W - gap * (bins - 1)) / bins;
    var floor = H * 0.96;
    var maxH = H * 0.5;
    for (var i = 0; i < bins; i++) {
      var v = vals[i];
      var h = v * maxH;
      var x = i * (bw + gap);
      var g = ctx.createLinearGradient(0, floor - h, 0, floor);
      g.addColorStop(0, 'rgba(127,230,255,' + (0.55 + 0.4 * v) + ')');
      g.addColorStop(1, 'rgba(122,79,209,0.08)');
      ctx.fillStyle = g;
      ctx.fillRect(x, floor - h, bw, h);
      // peak tick
      ctx.fillStyle = 'rgba(228,176,90,' + (0.25 + 0.6 * v) + ')';
      ctx.fillRect(x, floor - h - 3, bw, 2);
    }
    ctx.fillStyle = 'rgba(242,237,247,0.14)';
    ctx.fillRect(0, floor + 1, W, 1);
  }

  function frame(now) {
    t = now;
    for (var i = 0; i < bins; i++) {
      target[i] = model(i, now);
      vals[i] += (target[i] - vals[i]) * (target[i] > vals[i] ? 0.35 : 0.08);
    }
    draw();
    if (!reduce && visible) requestAnimationFrame(frame);
  }

  var visible = true;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) {
      var was = visible; visible = e[0].isIntersecting;
      if (visible && !was && !reduce) requestAnimationFrame(frame);
    }).observe(c);
  }
  c.parentElement.addEventListener('mousemove', function (e) {
    var r = c.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
  });
  c.parentElement.addEventListener('mouseleave', function () { mouse.x = -1; mouse.y = -1; });
  window.addEventListener('resize', resize);
  resize();
  if (reduce) { for (var i = 0; i < bins; i++) vals[i] = model(i, 1000); draw(); }
  else requestAnimationFrame(frame);
})();
