/*
 * app.js — Study Hub shell behaviour.
 *
 * - Theme toggle: Light / Dark / System, persisted in localStorage (key: sh-theme).
 *   The pre-paint script in base.html sets data-theme before first paint; this
 *   module keeps the UI in sync and handles mode changes at runtime.
 * - Mobile drawer: slide-in panel with overlay, Esc to close, focus trap, scroll lock.
 * - User menu (desktop): Settings + Sign out (POST form), click outside / Esc to close.
 * - window.showToast(message, {type, duration}) — toast helper.
 * - window.apiFetch(input, init) — fetch wrapper that adds the CSRF token header
 *   from <meta name="csrf-token"> and sends JSON bodies by default.
 */

(function () {
  'use strict';

  var html = document.documentElement;
  var THEME_KEY = 'sh-theme';
  var MODES = ['light', 'dark', 'system'];

  // ------------------------------------------------------------------ Theme

  function readMeta(name) {
    var el = document.querySelector('meta[name="' + name + '"]');
    return el ? el.getAttribute('content') : null;
  }

  function resolveMode(mode) {
    if (mode === 'system') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches
        ? 'dark'
        : 'light';
    }
    return mode;
  }

  function applyTheme(mode) {
    var resolved = resolveMode(mode);
    html.setAttribute('data-theme', resolved);
    html.setAttribute('data-sh-theme-mode', mode);
    syncThemeUI(mode);
  }

  function getThemeMode() {
    var saved = localStorage.getItem(THEME_KEY);
    if (MODES.indexOf(saved) === -1) {
      saved = 'system';
    }
    return saved;
  }

  function cycleTheme() {
    var current = getThemeMode();
    var next = MODES[(MODES.indexOf(current) + 1) % MODES.length];
    localStorage.setItem(THEME_KEY, next);
    applyTheme(next);
  }

  function syncThemeUI(mode) {
    var label = mode.charAt(0).toUpperCase() + mode.slice(1);
    var toggles = document.querySelectorAll('[data-sh-theme-toggle]');
    toggles.forEach(function (el) {
      el.setAttribute('aria-pressed', mode === el.dataset.shThemeMode ? 'true' : 'false');
      if (el.classList.contains('sh-theme-toggle')) {
        el.title = 'Theme: ' + label;
      }
    });
    var labels = document.querySelectorAll('.sh-theme-label');
    labels.forEach(function (el) {
      el.textContent = label;
    });
  }

  var systemMedia = window.matchMedia('(prefers-color-scheme: dark)');
  systemMedia.addEventListener('change', function () {
    if (getThemeMode() === 'system') {
      applyTheme('system');
    }
  });

  // ------------------------------------------------------------------ Drawer

  var drawer = document.getElementById('sh-drawer');
  var drawerToggle = document.getElementById('sh-menu-toggle');
  var drawerClose = document.querySelector('.sh-drawer-close');
  var drawerOverlay = document.querySelector('.sh-drawer-overlay');
  var previousFocus = null;

  function focusableElements(container) {
    return Array.prototype.slice.call(
      container.querySelectorAll(
        'a[href], button, input, select, textarea, [tabindex]:not([tabindex="-1"])'
      )
    ).filter(function (el) { return !el.hasAttribute('disabled'); });
  }

  function trapFocus(event) {
    if (!drawer || drawer.getAttribute('data-open') !== 'true') {
      return;
    }
    if (event.key !== 'Tab') {
      return;
    }
    var elements = focusableElements(drawer.querySelector('.sh-drawer-panel'));
    if (elements.length === 0) {
      return;
    }
    var index = elements.indexOf(document.activeElement);
    var next;
    if (event.shiftKey) {
      next = index <= 0 ? elements[elements.length - 1] : elements[index - 1];
    } else {
      next = index >= elements.length - 1 ? elements[0] : elements[index + 1];
    }
    if (next && next !== document.activeElement) {
      event.preventDefault();
      next.focus();
    }
  }

  function openDrawer() {
    if (!drawer) {
      return;
    }
    previousFocus = document.activeElement;
    drawer.setAttribute('data-open', 'true');
    drawer.setAttribute('aria-hidden', 'false');
    html.classList.add('sh-scroll-lock');
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        closeDrawer();
      }
    });
    document.addEventListener('keydown', trapFocus);
    var panel = drawer.querySelector('.sh-drawer-panel');
    var first = focusableElements(panel)[0];
    if (first) {
      first.focus();
    }
  }

  function closeDrawer() {
    if (!drawer) {
      return;
    }
    drawer.setAttribute('data-open', 'false');
    drawer.setAttribute('aria-hidden', 'true');
    html.classList.remove('sh-scroll-lock');
    document.removeEventListener('keydown', trapFocus);
    if (previousFocus) {
      previousFocus.focus();
      previousFocus = null;
    }
  }

  if (drawerToggle && drawer) {
    drawerToggle.addEventListener('click', function () {
      if (drawer.getAttribute('data-open') === 'true') {
        closeDrawer();
      } else {
        openDrawer();
      }
    });
  }

  if (drawerClose) {
    drawerClose.addEventListener('click', closeDrawer);
  }

  if (drawerOverlay) {
    drawerOverlay.addEventListener('click', closeDrawer);
  }

  // Close drawer when clicking a link (navigation)
  if (drawer) {
    drawer.addEventListener('click', function (event) {
      var link = event.target.closest('a');
      if (link && link.getAttribute('href') && !link.getAttribute('target')) {
        closeDrawer();
      }
    });
  }

  // ------------------------------------------------------------------ User menu (desktop)

  var userMenu = document.querySelector('.sh-user-menu');
  var userBtn = document.querySelector('.sh-user-btn');
  var userMenuEl = document.querySelector('.sh-user-menu .sh-menu, #user-menu, [data-sh-user-menu] .sh-menu')
    || (userMenu ? userMenu.querySelector('.sh-menu') : null);

  // Fallback: the sign-out/settings list is rendered directly; find any .sh-menu inside .sh-user-menu
  if (!userMenuEl && userMenu) {
    userMenuEl = userMenu.querySelector('.sh-menu');
  }

  function closeUserMenu() {
    if (!userMenuEl) {
      return;
    }
    userMenuEl.setAttribute('hidden', '');
    if (userBtn) {
      userBtn.setAttribute('aria-expanded', 'false');
    }
  }

  function toggleUserMenu() {
    if (!userMenuEl || !userBtn) {
      return;
    }
    var expanded = userBtn.getAttribute('aria-expanded') === 'true';
    if (expanded) {
      closeUserMenu();
    } else {
      userMenuEl.removeAttribute('hidden');
      userBtn.setAttribute('aria-expanded', 'true');
    }
  }

  if (userBtn) {
    userBtn.addEventListener('click', function (event) {
      event.stopPropagation();
      toggleUserMenu();
    });
  }

  document.addEventListener('click', function (event) {
    if (userMenu && userMenuEl && !userMenu.contains(event.target)) {
      closeUserMenu();
    }
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      closeDrawer();
      closeUserMenu();
    }
  });

  // ------------------------------------------------------------------ Theme toggle wiring

  document.addEventListener('click', function (event) {
    var toggle = event.target.closest('[data-sh-theme-toggle]');
    if (!toggle) {
      return;
    }
    event.preventDefault();
    var mode = toggle.getAttribute('data-sh-theme-mode');
    if (MODES.indexOf(mode) !== -1) {
      localStorage.setItem(THEME_KEY, mode);
      applyTheme(mode);
    } else {
      cycleTheme();
    }
  });

  // ------------------------------------------------------------------ Toast helper

  function showToast(message, options) {
    options = options || {};
    var type = options.type || 'default';
    var duration = options.duration === undefined ? 3000 : options.duration;

    var container = document.querySelector('.sh-toasts');
    if (!container) {
      container = document.createElement('div');
      container.className = 'sh-toasts';
      container.setAttribute('aria-live', 'polite');
      container.setAttribute('aria-atomic', 'true');
      document.body.appendChild(container);
    }

    var toast = document.createElement('div');
    toast.className = 'sh-toast' + (type === 'success' ? ' sh-toast--success' : type === 'error' ? ' sh-toast--error' : '');
    var iconName = type === 'success' ? 'check' : type === 'error' ? 'alert' : 'guide';
    toast.innerHTML =
      '<svg class="sh-icon"><use href="/static/icons.svg#icon-' + iconName + '"></use></svg>' +
      '<div>' + escapeHtml(message) + '</div>';
    container.appendChild(toast);

    if (duration > 0) {
      setTimeout(function () {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(6px)';
        toast.style.transition = 'opacity 0.2s ease, transform 0.2s ease';
        setTimeout(function () {
          if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
          }
        }, 200);
      }, duration);
    }
  }

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  // ------------------------------------------------------------------ apiFetch wrapper

  function apiFetch(input, init) {
    init = init || {};
    var headers = init.headers || {};
    var token = readMeta('csrf-token');
    if (token) {
      headers['X-CSRF-Token'] = token;
    }
    if (init.body && typeof init.body !== 'string' && !(init.body instanceof FormData)) {
      headers['Content-Type'] = 'application/json';
      init.body = JSON.stringify(init.body);
    }
    init.headers = headers;
    return fetch(input, init);
  }

  // ------------------------------------------------------------------ Exports

  window.StudyHub = {
    applyTheme: applyTheme,
    getThemeMode: getThemeMode,
    cycleTheme: cycleTheme,
    openDrawer: openDrawer,
    closeDrawer: closeDrawer,
    showToast: showToast,
  };

  window.showToast = showToast;
  window.apiFetch = apiFetch;

  // Apply theme after DOM is ready (pre-paint script already set data-theme;
  // this just syncs the toggle UI attributes).
  document.addEventListener('DOMContentLoaded', function () {
    applyTheme(getThemeMode());
  });
})();
