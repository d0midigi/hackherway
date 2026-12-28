document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.code-block__copy').forEach(button => {
    button.addEventListener('click', async () => {
      const block = button.closest('.code-block');
      const code = block && block.querySelector('pre');
      if (!code) return;
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = 'Copied';
      } catch {
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(code);
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = 'Selected';
      }
      window.setTimeout(() => { button.textContent = 'Copy'; }, 1600);
    });
  });
});
