(() => {
  'use strict';
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#mobile-nav');
  const setMenu = open => {
    menu.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-label', open ? menu.dataset.closeLabel : menu.dataset.openLabel);
    nav.hidden = !open;
  };
  menu?.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') { setMenu(false); menu.focus(); }
  });
  const desktop = matchMedia('(min-width: 801px)');
  desktop.addEventListener('change', () => { if (desktop.matches && menu) setMenu(false); });

  // Deliberately synthetic distributions. This component is not connected to a model API.
  const examples = [[64, 24, 12], [18, 68, 14], [16, 22, 62]];
  document.querySelectorAll('[data-profile]').forEach(button => {
    button.addEventListener('click', () => {
      document.querySelectorAll('[data-profile]').forEach(other => {
        other.classList.toggle('active', other === button);
        other.setAttribute('aria-pressed', String(other === button));
      });
      examples[Number(button.dataset.profile)].forEach((value, index) => {
        document.querySelector(`[data-probability="${index}"]`).textContent = `${value}%`;
        document.querySelector(`[data-response="${index}"]`).style.setProperty('--value', `${value}%`);
      });
    });
  });

  const canvas = document.querySelector('#field-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  canvas.parentElement.classList.add('canvas-ready');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const points = [];
  const count = 2100;
  const golden = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < count; i++) {
    const y = 1 - (i / (count - 1)) * 2;
    const r = Math.sqrt(1 - y * y);
    points.push({x: Math.cos(golden * i) * r, y, z: Math.sin(golden * i) * r, size: .65 + ((i * 37) % 11) / 12});
  }
  let width = 0, height = 0, frame = 0, visible = true, angle = .3;
  const render = () => {
    ctx.clearRect(0, 0, width, height);
    const cx = width * .53, cy = height * .425, radius = Math.min(width * .37, height * .335);
    const glow = ctx.createRadialGradient(cx + radius * .25, cy - radius * .3, 0, cx, cy, radius * 1.4);
    glow.addColorStop(0, 'rgba(197,107,168,0.09)'); glow.addColorStop(.6, 'rgba(197,107,168,0.035)'); glow.addColorStop(1, 'rgba(197,107,168,0)');
    ctx.fillStyle = glow; ctx.fillRect(0, 0, width, height);
    const c = Math.cos(angle), s = Math.sin(angle), tilt = -.22;
    const projected = points.map(p => {
      const x = p.x * c + p.z * s, z = -p.x * s + p.z * c;
      return {x: (x * Math.cos(tilt) - p.y * Math.sin(tilt)), y: x * Math.sin(tilt) + p.y * Math.cos(tilt), z, size:p.size};
    }).sort((a, b) => a.z - b.z);
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-.38);
    for (let n = 0; n < 3; n++) {
      ctx.beginPath(); ctx.ellipse(0, 0, radius * (1.2 + n * .08), radius * (.32 + n * .1), 0, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(197,107,168,${.15 - n * .035})`; ctx.lineWidth = .7; ctx.stroke();
    }
    ctx.restore();
    projected.forEach(p => {
      const depth = (p.z + 1) / 2;
      const scale = 1 + p.z * .08;
      const warm = Math.max(0, Math.min(1, (p.x - p.y + .6) / 2));
      const red = Math.round(180 + 75 * warm), green = Math.round(94 + 66 * warm), blue = Math.round(168 - 60 * warm);
      ctx.beginPath(); ctx.arc(cx + p.x * radius * scale, cy + p.y * radius * scale, p.size * (.65 + depth * .55), 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${red},${green},${blue},${.12 + depth * .78})`; ctx.fill();
    });
    // Sparse orbital points are visual accents, not data values.
    for (let i = 0; i < 22; i++) {
      const t = i * 2.399, r = radius * (1.2 + (i % 4) * .08);
      ctx.beginPath(); ctx.arc(cx + Math.cos(t) * r, cy + Math.sin(t) * r * .72, i % 5 === 0 ? 1.6 : .7, 0, Math.PI * 2);
      ctx.fillStyle = i % 5 === 0 ? '#ffad84' : '#c56ba87a'; ctx.fill();
    }
  };
  const resize = () => {
    const rect = canvas.getBoundingClientRect(); width = rect.width; height = rect.height;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); render();
  };
  let last = 0;
  const animate = time => {
    frame = 0;
    if (!visible || document.hidden || reduced.matches) return;
    if (time - last > 32) { angle += .002; render(); last = time; }
    frame = requestAnimationFrame(animate);
  };
  const sync = () => {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    if (visible && !document.hidden && !reduced.matches) frame = requestAnimationFrame(animate);
    else render();
  };
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(entries => { visible = entries[0].isIntersecting; sync(); }).observe(canvas);
  reduced.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  resize(); sync();
})();
