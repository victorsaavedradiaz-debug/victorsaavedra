(() => {
  const hint = document.getElementById('country-tooltip');
  const markers = [...document.querySelectorAll('button.flag')];
  let shown = null, pinned = null;
  const place = () => {
    if (!shown) return;
    const r = shown.getBoundingClientRect();
    const box = hint.getBoundingClientRect();
    const x = Math.max(8, Math.min(innerWidth - box.width - 8, (r.left + r.right - box.width) / 2));
    const above = r.top - box.height - 4;
    hint.style.left = x + 'px';
    hint.style.top = (above < 8 ? Math.min(innerHeight - box.height - 6, r.bottom + 5) : above) + 'px';
  };
  function show(button) {
    if (shown && shown !== button) shown.removeAttribute('data-active');
    shown = button;
    shown.dataset.active = '';
    hint.textContent = button.getAttribute('aria-label');
    hint.hidden = false;
    place();
  }
  function hide() {
    if (shown) shown.removeAttribute('data-active');
    shown = null; hint.hidden = true;
  }
  markers.forEach((button) => {
    button.addEventListener('pointerenter', (e) => {
      if (e.pointerType === 'touch') return;
      if (pinned !== button) pinned = null;
      show(button);
    });
    button.addEventListener('pointerleave', (e) => {
      if (e.pointerType !== 'touch' && pinned !== button && shown === button && !button.matches(':focus-visible')) hide();
    });
    button.addEventListener('focus', () => { if (button.matches(':focus-visible')) show(button); });
    button.addEventListener('blur', () => { if (pinned === button) pinned = null; if (shown === button) hide(); });
    button.addEventListener('click', () => {
      if (pinned === button) { pinned = null; hide(); }
      else { pinned = button; show(button); }
    });
  });
  document.addEventListener('pointerdown', (ev) => { if (!ev.target.closest('.flag')) { pinned = null; hide(); } });
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') { pinned = null; hide(); } });
  window.addEventListener('resize',place,{passive:true});
  window.addEventListener('scroll',place,{passive:true,capture:true});
  document.querySelector('.europe-jump').addEventListener('click', () => {
    requestAnimationFrame(() => {document.getElementById('europa').focus({preventScroll:true});});
  });
})();
