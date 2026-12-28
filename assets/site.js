(() => {
  'use strict';

  const scriptUrl = document.currentScript && document.currentScript.src;
  const siteRoot = scriptUrl ? new URL('../', scriptUrl) : new URL('./', window.location.href);
  const catalog = window.HHW_CATALOG || { pages: [], collections: [] };
  const pages = Array.isArray(catalog.pages) ? catalog.pages : [];
  const collections = Array.isArray(catalog.collections) ? catalog.collections : [];
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const defaultCollections = [
    ['start', 'Start Here'], ['library', 'Bibliotect'], ['knowledge', 'Knowledge Base'],
    ['domains', 'Cyber Domains'], ['writing', 'Security Ramblings'], ['docs', 'Docs & Tools'],
    ['research', 'Research'], ['frontend', 'Frontend & CodePen'], ['interactive', 'Music & Interactive'],
    ['reference', 'Reference'], ['blog', 'Blog'], ['design', 'Design Archive']
  ];

  const icons = {
    home: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 11 9-8 9 8"/><path d="M5 10v10h14V10M9 20v-6h6v6"/></svg>',
    grid: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>',
    search: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>',
    close: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>'
  };

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>'"]/g, character => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;'
    })[character]);
  }

  function encodePath(path) {
    return String(path).split('/').map(segment => encodeURIComponent(segment)).join('/');
  }

  function pageUrl(path) {
    return new URL(encodePath(path), siteRoot).href;
  }

  function indexUrl(params = {}) {
    const url = new URL(encodePath('site-index.html'), siteRoot);
    Object.entries(params).forEach(([key, value]) => {
      if (value) url.searchParams.set(key, value);
    });
    return url.href;
  }

  function cleanTitle(value) {
    return String(value || 'Untitled page')
      .replace(/\s+/g, ' ')
      .replace(/\s*[|—–-]\s*hackherway.*$/i, '')
      .trim() || 'HackHerWay';
  }

  function searchable(value) {
    return String(value || '').toLowerCase().replace(/[-_]+/g, ' ').replace(/\s+/g, ' ').trim();
  }

  function fallbackTitle(path) {
    const overrides = {
      'index.html': 'HackHerWay — Unified Cyber Archive',
      'site-index.html': 'Complete Site Archive — HackHerWay',
      'glossary.html': 'Cybersecurity Glossary',
      'bibliotech/index.html': 'Bibliotect — PDF & EPUB Cyber Library',
      'frontend-projects/codepen-portfolio.html': 'CodePen Portfolio & Frontend Studies',
      'security-ramblings/active-directory/blog-ad-attack-and-defense.html': 'Active Directory Attack & Defense'
    };
    if (overrides[path]) return overrides[path];
    const parts = path.split('/');
    let stem = parts[parts.length - 1].replace(/\.html$/i, '');
    if (/^index(?:_new)?$/i.test(stem) && parts.length > 1) stem = parts[parts.length - 2];
    return stem.replace(/[-_]+/g, ' ').replace(/\b\w/g, letter => letter.toUpperCase()) || 'Untitled Page';
  }

  function fallbackCollection(path) {
    const lower = path.toLowerCase();
    if (lower.startsWith('bibliotech/')) return 'library';
    if (lower.startsWith('cyberpedia/') || lower.startsWith('cybersecurity-knowledgebase/') || lower.startsWith('acs/')) return 'knowledge';
    if (lower.startsWith('cyberepo/')) return 'domains';
    if (lower.startsWith('security-ramblings/')) return 'writing';
    if (lower.startsWith('vulnerability-management-and-research/')) return 'research';
    if (lower.startsWith('frontend-projects/') || lower.startsWith('project/')) return 'frontend';
    if (lower.startsWith('docs/')) return lower === 'docs/index.html' || lower === 'docs/ytclone/index.html' ? 'design' : 'docs';
    if (lower.startsWith('blog/')) return 'blog';
    if (lower.includes('glossary')) return 'reference';
    if (/^(beatdrop|groovebox|sexy-groovebox|scrospizzle|quantum|od|tappyloaf|ding|dnb-machine)\.html$/.test(lower)) return 'interactive';
    return 'start';
  }

  async function loadRepositoryFallback() {
    const needsPages = !pages.length;
    const needsLibrary = !Array.isArray(window.HHW_LIBRARY) || !window.HHW_LIBRARY.length;
    if (!needsPages && !needsLibrary) return;
    if (!collections.length) collections.push(...defaultCollections.map(([id, name]) => ({ id, name })));

    const response = await fetch('https://api.github.com/repos/d0midigi/hackherway/git/trees/master?recursive=1', {
      headers: { Accept: 'application/vnd.github+json' }
    });
    if (!response.ok) throw new Error(`Repository catalog request failed: ${response.status}`);
    const tree = await response.json();
    const files = Array.isArray(tree.tree) ? tree.tree : [];
    if (needsPages) {
      const featured = new Set(['glossary.html', 'bibliotech/index.html', 'frontend-projects/codepen-portfolio.html', 'hhw-docs.html', 'groovebox.html']);
      pages.push(...files
        .filter(item => item.type === 'blob' && /\.html$/i.test(item.path) && item.path !== '404.html' && !item.path.startsWith('scripts/') && !item.path.startsWith('.github/'))
        .map(item => ({
          path: item.path,
          title: fallbackTitle(item.path),
          collection: fallbackCollection(item.path),
          keywords: item.path.split('/').slice(0, -1).join(' ').replace(/-/g, ' '),
          ...(item.size < 12 ? { placeholder: true } : {}),
          ...(featured.has(item.path) && item.size >= 12 ? { featured: true } : {})
        })));
    }
    if (needsLibrary) {
      window.HHW_LIBRARY = files
        .filter(item => item.type === 'blob' && /\.pdf$/i.test(item.path))
        .map(item => {
          const parts = item.path.split('/');
          const filename = parts[parts.length - 1];
          let title = filename.replace(/\.pdf$/i, '').replace(/[-_]+/g, ' ');
          if (/^#?\d+$/.test(title)) title = `${parts[parts.length - 2].replace(/-/g, ' ')} — Document ${title}`;
          return { path: item.path, title, category: parts.length > 2 ? parts[1] : 'miscellaneous' };
        });
    }
  }

  function buildShell() {
    if (document.querySelector('[data-hhw-shell]')) return;

    document.body.classList.add('hhw-shell-mounted');
    document.body.id = document.body.id || 'hhw-page-body';

    const shell = document.createElement('header');
    shell.className = 'hhw-shell';
    shell.id = 'hhw-top';
    shell.dataset.hhwShell = 'true';
    shell.innerHTML = `
      <a class="hhw-shell__brand" href="${pageUrl('index.html')}" aria-label="HackHerWay home">
        <span class="hhw-shell__mark" aria-hidden="true"></span>
        <span>hackherway</span>
      </a>
      <span class="hhw-shell__current">${escapeHtml(cleanTitle(document.title))}</span>
      <nav class="hhw-shell__nav" aria-label="Site navigation">
        <a class="hhw-shell__link" href="${pageUrl('index.html')}">${icons.home}<span class="hhw-shell__link-label">Home</span></a>
        <a class="hhw-shell__link hhw-shell__link--archive" href="${indexUrl()}">${icons.grid}<span>Archive</span></a>
        <button class="hhw-shell__button hhw-shell__button--browse" type="button" data-hhw-open aria-haspopup="dialog" aria-controls="hhw-site-drawer">${icons.grid}<span>Browse</span></button>
      </nav>`;
    document.body.prepend(shell);

    const drawer = document.createElement('dialog');
    drawer.className = 'hhw-drawer';
    drawer.id = 'hhw-site-drawer';
    drawer.dataset.hhwDrawer = 'true';
    drawer.setAttribute('aria-labelledby', 'hhw-drawer-title');
    drawer.innerHTML = `
      <div class="hhw-drawer__header">
        <h2 class="hhw-drawer__title" id="hhw-drawer-title">Where to?</h2>
        <button class="hhw-drawer__close" type="button" data-hhw-close aria-label="Close site navigation">${icons.close}</button>
      </div>
      <div class="hhw-drawer__search">
        <label class="hhw-sr-only" for="hhw-drawer-query" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0">Search every site page</label>
        <input id="hhw-drawer-query" type="search" placeholder="Search titles, paths, topics…" autocomplete="off">
        ${icons.search}
      </div>
      <div class="hhw-drawer__body">
        <div data-hhw-collections>
          <p class="hhw-drawer__label">Collections</p>
          <div class="hhw-drawer__collections">
            ${collections.map(collection => `
              <a class="hhw-drawer__collection" href="${indexUrl({ collection: collection.id })}">
                <span>${escapeHtml(collection.name)}</span>
                <span>${pages.filter(page => page.collection === collection.id).length}</span>
              </a>`).join('')}
          </div>
          <p class="hhw-drawer__label">Quick destinations</p>
        </div>
        <div class="hhw-drawer__results" data-hhw-results></div>
      </div>
      <div class="hhw-drawer__footer">
        <a class="hhw-drawer__all" href="${indexUrl()}"><span>Explore the complete archive</span>${icons.arrow}</a>
      </div>`;
    document.body.append(drawer);

    const query = drawer.querySelector('#hhw-drawer-query');
    const results = drawer.querySelector('[data-hhw-results]');
    const collectionsBlock = drawer.querySelector('[data-hhw-collections]');
    const openButton = shell.querySelector('[data-hhw-open]');
    const closeButton = drawer.querySelector('[data-hhw-close]');

    function renderResults(value = '') {
      const term = searchable(value);
      const matches = term
        ? pages.filter(page => !page.placeholder && searchable(`${page.title} ${page.path} ${page.collection} ${page.keywords || ''}`).includes(term))
        : pages.filter(page => page.featured && !page.placeholder).slice(0, 8);

      collectionsBlock.hidden = Boolean(term);
      results.setAttribute('aria-live', 'polite');
      if (!matches.length) {
        results.innerHTML = `<p class="hhw-drawer__empty">No pages match “${escapeHtml(value)}”. Try a topic, filename, or collection.</p>`;
        return;
      }

      results.innerHTML = matches.slice(0, 40).map(page => `
        <a class="hhw-drawer__result" href="${pageUrl(page.path)}">
          <strong>${escapeHtml(page.title)}</strong>
          <small>${escapeHtml(page.path)}</small>
        </a>`).join('') + (matches.length > 40
          ? `<a class="hhw-drawer__all" href="${indexUrl({ q: value })}"><span>See all ${matches.length} matches</span>${icons.arrow}</a>`
          : '');
    }

    function openDrawer() {
      renderResults('');
      if (typeof drawer.showModal === 'function') drawer.showModal();
      else drawer.setAttribute('open', '');
      window.setTimeout(() => query.focus(), reducedMotion.matches ? 0 : 120);
    }

    function closeDrawer() {
      if (typeof drawer.close === 'function') drawer.close();
      else drawer.removeAttribute('open');
      openButton.focus();
    }

    openButton.addEventListener('click', openDrawer);
    closeButton.addEventListener('click', closeDrawer);
    query.addEventListener('input', () => renderResults(query.value));
    drawer.addEventListener('click', event => {
      if (event.target === drawer) closeDrawer();
    });
    drawer.addEventListener('cancel', event => {
      event.preventDefault();
      closeDrawer();
    });

    buildFooter();
    adjustLegacyFixedRegions();
  }

  function buildFooter() {
    if (document.querySelector('[data-hhw-footer]')) return;
    const footer = document.createElement('footer');
    footer.className = 'hhw-site-footer';
    footer.dataset.hhwFooter = 'true';
    footer.innerHTML = `
      <a class="hhw-site-footer__brand" href="${pageUrl('index.html')}">hackherway <span style="color:var(--hhw-accent)">■</span></a>
      <nav class="hhw-site-footer__links" aria-label="Footer navigation">
        <a href="${pageUrl('index.html')}">Home</a>
        <a href="${indexUrl()}">All pages</a>
        <a href="https://github.com/d0midigi/hackherway" target="_blank" rel="noopener noreferrer">GitHub repository</a>
        <a href="#hhw-top">Back to top ↑</a>
      </nav>`;
    document.body.append(footer);
  }

  function adjustLegacyFixedRegions() {
    if (document.body.classList.contains('hhw-page')) return;
    const shellHeight = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hhw-shell-height')) || 64;
    const candidates = document.querySelectorAll('body > header, body > nav, body > .header, body > .navbar, body > .topbar, body > .sidebar, body > #header, body > #navbar');
    candidates.forEach(element => {
      if (element.hasAttribute('data-hhw-shell')) return;
      const style = getComputedStyle(element);
      if (style.position !== 'fixed') return;
      const rect = element.getBoundingClientRect();
      if (rect.top <= 1 && rect.height < window.innerHeight * 0.45) {
        element.style.top = `${rect.top + shellHeight}px`;
      }
    });
  }

  function initLibrary() {
    const root = document.querySelector('[data-hhw-library]');
    if (!root) return;
    const documents = Array.isArray(window.HHW_LIBRARY) ? window.HHW_LIBRARY : [];
    const input = root.querySelector('#hhw-library-query');
    const select = root.querySelector('#hhw-library-category');
    const list = root.querySelector('[data-hhw-library-list]');
    const count = root.querySelector('[data-hhw-library-count]');
    const clear = root.querySelector('[data-hhw-library-clear]');
    const empty = root.querySelector('[data-hhw-library-empty]');
    const categories = [...new Set(documents.map(document => document.category))].sort((a, b) => a.localeCompare(b));
    const label = value => value.replace(/[-_]+/g, ' ').replace(/\b\w/g, letter => letter.toUpperCase());
    const params = new URLSearchParams(window.location.search);

    root.querySelector('[data-hhw-library-total]').textContent = String(documents.length);
    root.querySelector('[data-hhw-library-categories]').textContent = String(categories.length);
    select.innerHTML = '<option value="">All subject areas</option>' + categories.map(category =>
      `<option value="${escapeHtml(category)}">${escapeHtml(label(category))} (${documents.filter(document => document.category === category).length})</option>`
    ).join('');
    input.value = params.get('q') || '';
    select.value = categories.includes(params.get('category')) ? params.get('category') : '';

    function render() {
      const term = searchable(input.value);
      const category = select.value;
      const matches = documents.filter(document => {
        const inCategory = !category || document.category === category;
        return inCategory && (!term || searchable(`${document.title} ${document.path} ${document.category}`).includes(term));
      });
      count.textContent = `${matches.length} of ${documents.length} documents`;
      list.innerHTML = matches.map(document => `
        <a class="hhw-index-item" href="${pageUrl(document.path)}" target="_blank" rel="noopener noreferrer">
          <span class="hhw-index-item__title">${escapeHtml(document.title)}</span>
          <span class="hhw-index-item__path">${escapeHtml(document.path)}</span>
          <span class="hhw-index-item__collection">PDF · ${escapeHtml(label(document.category))}</span>
        </a>`).join('');
      empty.style.display = matches.length ? 'none' : 'block';
      list.hidden = !matches.length;
      const url = new URL(window.location.href);
      if (term) url.searchParams.set('q', input.value.trim());
      else url.searchParams.delete('q');
      if (category) url.searchParams.set('category', category);
      else url.searchParams.delete('category');
      history.replaceState(null, '', url);
    }

    input.addEventListener('input', render);
    select.addEventListener('change', render);
    clear.addEventListener('click', () => {
      input.value = '';
      select.value = '';
      render();
      input.focus();
    });
    render();
  }

  function initHome() {
    document.querySelectorAll('[data-hhw-total-pages]').forEach(element => {
      element.textContent = String(pages.length);
    });
    document.querySelectorAll('[data-hhw-total-collections]').forEach(element => {
      element.textContent = String(collections.length);
    });
    document.querySelectorAll('[data-hhw-collection-count]').forEach(element => {
      const id = element.getAttribute('data-hhw-collection-count');
      element.textContent = `${pages.filter(page => page.collection === id).length} pages`;
    });
  }

  function initArchive() {
    const root = document.querySelector('[data-hhw-archive]');
    if (!root) return;

    const input = root.querySelector('#hhw-archive-query');
    const select = root.querySelector('#hhw-archive-collection');
    const list = root.querySelector('[data-hhw-archive-list]');
    const count = root.querySelector('[data-hhw-archive-count]');
    const clear = root.querySelector('[data-hhw-archive-clear]');
    const empty = root.querySelector('[data-hhw-archive-empty]');
    const includePlaceholders = root.querySelector('#hhw-archive-placeholders');
    const params = new URLSearchParams(window.location.search);

    select.innerHTML = '<option value="">All collections</option>' + collections.map(collection =>
      `<option value="${escapeHtml(collection.id)}">${escapeHtml(collection.name)} (${pages.filter(page => page.collection === collection.id).length})</option>`
    ).join('');

    input.value = params.get('q') || '';
    const requestedCollection = params.get('collection') || '';
    select.value = collections.some(collection => collection.id === requestedCollection) ? requestedCollection : '';

    function render() {
      const term = searchable(input.value);
      const collection = select.value;
      const matches = pages.filter(page => {
        const inCollection = !collection || page.collection === collection;
        const included = includePlaceholders.checked || !page.placeholder;
        const haystack = searchable(`${page.title} ${page.path} ${page.keywords || ''}`);
        return inCollection && included && (!term || haystack.includes(term));
      });

      const hiddenPlaceholders = pages.filter(page => page.placeholder && !includePlaceholders.checked).length;
      count.textContent = `${matches.length} of ${pages.length} pages${hiddenPlaceholders ? ` · ${hiddenPlaceholders} placeholders hidden` : ''}`;
      list.innerHTML = matches.map(page => `
        <a class="hhw-index-item" href="${pageUrl(page.path)}">
          <span class="hhw-index-item__title">${escapeHtml(page.title)}</span>
          <span class="hhw-index-item__path">${escapeHtml(page.path)}</span>
          <span class="hhw-index-item__collection">${page.placeholder ? 'Legacy placeholder · ' : ''}${escapeHtml(collections.find(item => item.id === page.collection)?.name || page.collection)}</span>
        </a>`).join('');
      empty.style.display = matches.length ? 'none' : 'block';
      list.hidden = !matches.length;

      const url = new URL(window.location.href);
      if (term) url.searchParams.set('q', input.value.trim());
      else url.searchParams.delete('q');
      if (collection) url.searchParams.set('collection', collection);
      else url.searchParams.delete('collection');
      history.replaceState(null, '', url);
    }

    input.addEventListener('input', render);
    select.addEventListener('change', render);
    includePlaceholders.addEventListener('change', render);
    clear.addEventListener('click', () => {
      input.value = '';
      select.value = '';
      includePlaceholders.checked = false;
      render();
      input.focus();
    });
    render();
  }

  async function init() {
    try {
      await loadRepositoryFallback();
    } catch (error) {
      console.warn('Using the available local catalog; live repository fallback is unavailable.', error.message);
    }
    buildShell();
    initHome();
    initArchive();
    initLibrary();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
