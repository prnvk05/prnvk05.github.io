/* Shared minimal enhancement. The site navigation and content work without JS. */
document.querySelectorAll('[data-email]').forEach(function (link) {
  link.href = 'mailto:' + 'pranavkanuparthi' + '@' + 'gmail.com';
});
