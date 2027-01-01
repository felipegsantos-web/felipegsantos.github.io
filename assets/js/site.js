/* Language choice, light and dark, menu on phones, filters, folded texts and links to a filtered-out item.
   Every page reads well without this file: the controls appear only when head.html has set .js on <html>. */
(() => {
  const root = document.documentElement;
  const $ = (selector, from = document) => from.querySelector(selector);
  const $$ = (selector, from = document) => [...from.querySelectorAll(selector)];

  /* ---------- language: remember the choice for the redirect at /, and go to the same place of the page ---------- */
  $$('[data-lang-btn]').forEach((a) =>
    a.addEventListener('click', () => {
      document.cookie = `site_lang=${a.dataset.langBtn};max-age=31536000;path=/;SameSite=Lax`;
      a.hash = location.hash;
    })
  );

  /* ---------- light and dark: the system setting until the visitor chooses ---------- */
  const themeButton = $('.theme-toggle');
  const chosen = () => {
    try {
      return localStorage.getItem('site-theme');
    } catch {
      return null;
    }
  };
  const setTheme = (theme) => {
    root.dataset.theme = theme;
    themeButton?.setAttribute('aria-label', theme === 'dark' ? themeButton.dataset.labelToLight : themeButton.dataset.labelToDark);
  };
  setTheme(root.dataset.theme || 'light');
  themeButton?.addEventListener('click', () => {
    setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');
    try {
      localStorage.setItem('site-theme', root.dataset.theme);
    } catch {}
  });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
    if (!chosen()) setTheme(e.matches ? 'dark' : 'light');
  });

  /* ---------- header: a thin line under it once the page has moved ---------- */
  const header = $('.site-header');
  const mark = () => header?.classList.toggle('is-scrolled', scrollY > 8);
  addEventListener('scroll', mark, { passive: true });
  mark();

  /* ---------- menu on phones ---------- */
  const nav = $('.site-nav');
  const menu = $('.menu-button');
  if (nav && menu) {
    const setMenu = (open) => {
      nav.classList.toggle('is-open', open);
      menu.setAttribute('aria-expanded', String(open));
      menu.setAttribute('aria-label', open ? menu.dataset.labelClose : menu.dataset.labelOpen);
    };
    const isOpen = () => menu.getAttribute('aria-expanded') === 'true';
    menu.addEventListener('click', (e) => {
      setMenu(!isOpen());
      // opened with the keyboard: go to the first link, which comes before the button
      if (isOpen() && e.detail === 0) $('a', nav).focus();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && isOpen()) {
        setMenu(false);
        menu.focus();
      }
    });
    // the keyboard has moved on into the page, which the open menu would cover
    document.addEventListener('keyup', (e) => {
      if (e.key === 'Tab' && isOpen() && !header.contains(document.activeElement)) setMenu(false);
    });
    matchMedia('(min-width: 47.5625em)').addEventListener('change', () => setMenu(false));
  }

  /* ---------- folded texts: summaries, and the full endorsements of the book ---------- */
  $$('.toggle').forEach((button) =>
    button.addEventListener('click', () => {
      const open = document.getElementById(button.getAttribute('aria-controls')).classList.toggle('is-open');
      button.setAttribute('aria-expanded', String(open));
    })
  );

  /* ---------- filters: one choice at a time, a type or a theme. The year stands in the first visible row of each year ---------- */
  const list = $('[data-list]');
  if (list) {
    const items = [...list.children];
    const buttons = $$('.filter button');
    const themes = $('.filter-select select');
    const count = $('.filter-count');
    const matches = (item, value) =>
      item.dataset.only
        ? item.dataset.only === value
        : value === 'all' || item.dataset.group === value || (item.dataset.themes || '').split(' ').includes(value);
    const filter = (value, announce) => {
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === value)));
      if (themes) {
        const isTheme = [...themes.options].some((o) => o.value === value && value !== 'all');
        themes.value = isTheme ? value : 'all';
        themes.parentElement.classList.toggle('is-on', isTheme);
      }
      let last = '';
      let shown = 0;
      items.forEach((item) => {
        item.hidden = !matches(item, value);
        if (item.hidden) return;
        const year = $('.year', item);
        year.classList.toggle('is-repeated', year.textContent === last);
        last = year.textContent;
        shown += 1;
      });
      if (announce && count) count.textContent = `${shown} ${shown === 1 ? count.dataset.one : count.dataset.other}`;
    };
    buttons.forEach((b) => b.addEventListener('click', () => filter(b.dataset.filter, true)));
    themes?.addEventListener('change', () => filter(themes.value, true));

    /* a link to an item that the filter hides shows it */
    const reveal = () => {
      const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (!target || !target.hidden || !list.contains(target)) return;
      filter(target.dataset.only || 'all', false);
      target.scrollIntoView();
    };
    addEventListener('hashchange', reveal);
    /* back on the page: the browser may have put the chosen theme back in the menu */
    addEventListener('pageshow', () => {
      if (!themes || themes.value === 'all') return;
      filter(themes.value, false);
      reveal();
    });
    document.addEventListener('click', (e) => {
      if (e.target.closest('a[href^="#"]')) setTimeout(reveal);
    });
    reveal();
  }
})();
