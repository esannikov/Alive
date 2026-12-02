const dialog = document.querySelector('#zoom');
if (dialog && typeof dialog.showModal === 'function') {
  document.addEventListener('click', event => {
    const link = event.target.closest('a.photo');
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const image = document.querySelector('#enlarged');
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    document.querySelector('#legend').textContent = image.alt;
    dialog.showModal();
  });
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
}
