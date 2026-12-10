(() => {
  const menu = document.querySelector('.passport-nav');
  if (!menu) return;
  const links = Array.from(menu.querySelectorAll('a'));
  const sections = links.map(a => document.getElementById(a.hash.slice(1)));
  function markPosition() {
    const top = matchMedia('(max-width:680px)').matches ? 84 : 30;
    let active = 0;
    for (let i=0; i<sections.length; i++) {
      if (sections[i].getBoundingClientRect().top <= top) active = i;
    }
    links.forEach((a,i) => {
      if (i===active) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    });
  }
  let pending = false;
  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending=false; markPosition(); });
  }
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule);
  window.addEventListener('load',schedule);
  markPosition();
  menu.addEventListener('click',event => {
    if (event.target.closest('a') && document.body.classList.contains('menu-open')) {
      document.querySelector('#menu-toggle').click();
    }
  });
  const dialog = document.querySelector('#passport-zoom');
  const photos = Array.from(document.querySelectorAll('.character-passport .passport-photo,.character-passport [data-photo]'));
  if (!dialog || typeof dialog.showModal !== 'function') return;
  let index = 0;
  function show(n) {
    index = (n+photos.length)%photos.length;
    const link=photos[index], image=dialog.querySelector('img');
    image.src=link.href;
    image.alt=link.querySelector('img')?.alt || link.getAttribute('aria-label');
    const caption = link.closest('figure')?.querySelector('figcaption')?.textContent;
    const legend = dialog.querySelector('p');
    legend.textContent = caption || '';
    legend.hidden = !caption;
  }
  document.querySelector('.character-passport').addEventListener('click',event => {
    const link=event.target.closest('.passport-photo,[data-photo]');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    show(photos.indexOf(link));
    dialog.showModal();
  });
  dialog.addEventListener('click',event => {
    if (event.target===dialog) dialog.close();
    const step=event.target.closest('[data-step]');
    if (step) show(index+Number(step.dataset.step));
  });
  dialog.addEventListener('keydown',event => {
    if (event.key==='ArrowLeft' || event.key==='ArrowRight') {
      event.preventDefault(); show(index+(event.key==='ArrowLeft'?-1:1));
    }
  });
})();
