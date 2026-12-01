document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', () => {
    const btn = form.querySelector('button[type="submit"],button:not([type])');
    if (btn && !form.querySelector('input[type="file"]')) {
      btn.dataset.original = btn.innerText;
      btn.disabled = true;
      btn.innerText = 'Please wait...';
      setTimeout(() => { btn.disabled = false; btn.innerText = btn.dataset.original; }, 3500);
    }
  });
});
