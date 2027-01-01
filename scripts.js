(function () {
  'use strict';

  function initMobileMenu() {
    var toggle = document.getElementById('menuToggle');
    var menu = document.getElementById('mobile-menu');
    if (!toggle || !menu) return;

    var background = document.querySelectorAll('.page, .site-footer, .sidebar');
    var desktop = window.matchMedia('(min-width: 1024px)');
    var bar = toggle.closest ? toggle.closest('.mobile-bar') : null;
    var isOpen = false;
    var labelOpen = 'Open navigation menu';
    var labelClose = 'Close navigation menu';

    function setBackgroundInert(state) {
      Array.prototype.forEach.call(background, function (element) {
        if ('inert' in element) {
          element.inert = state;
        } else if (state) {
          element.setAttribute('inert', '');
        } else {
          element.removeAttribute('inert');
        }
      });
    }

    function menuLinks() {
      return Array.prototype.slice.call(menu.querySelectorAll('a[href]'));
    }

    function setToggleState(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? labelClose : labelOpen);
    }

    function updateMenuTop() {
      if (!isOpen) return;
      if (!bar) {
        menu.style.removeProperty('--menu-top');
        return;
      }
      var top = Math.max(0, Math.round(bar.getBoundingClientRect().bottom));
      menu.style.setProperty('--menu-top', top + 'px');
    }

    function openMenu() {
      if (isOpen) return;
      isOpen = true;
      menu.hidden = false;
      setToggleState(true);
      document.body.classList.add('menu-open');
      document.body.style.overflow = 'hidden';
      setBackgroundInert(true);
      updateMenuTop();
      var first = menu.querySelector('.mobile-link') || menu.querySelector('a[href]');
      if (first) first.focus();
    }

    function closeMenu(restoreFocus) {
      if (!isOpen) return;
      isOpen = false;
      menu.hidden = true;
      menu.style.removeProperty('--menu-top');
      setToggleState(false);
      document.body.classList.remove('menu-open');
      document.body.style.overflow = '';
      setBackgroundInert(false);
      if (restoreFocus) toggle.focus();
    }

    toggle.addEventListener('click', function () {
      if (isOpen) {
        closeMenu(true);
      } else {
        openMenu();
      }
    });

    menu.addEventListener('click', function (event) {
      var link = event.target.closest ? event.target.closest('a[href]') : null;
      if (link && menu.contains(link)) closeMenu(true);
    });

    document.addEventListener('keydown', function (event) {
      if (!isOpen) return;

      if (event.key === 'Escape') {
        event.preventDefault();
        closeMenu(true);
        return;
      }

      if (event.key !== 'Tab') return;

      var items = [toggle].concat(menuLinks());
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      var active = document.activeElement;
      var activeIndex = items.indexOf(active);

      if (event.shiftKey) {
        if (activeIndex <= 0) {
          event.preventDefault();
          last.focus();
        }
      } else if (activeIndex === -1 || activeIndex === items.length - 1) {
        event.preventDefault();
        first.focus();
      }
    });

    function handleResize() {
      if (desktop.matches) {
        if (isOpen) closeMenu(false);
        return;
      }
      updateMenuTop();
    }

    if (typeof desktop.addEventListener === 'function') {
      desktop.addEventListener('change', handleResize);
    } else if (typeof desktop.addListener === 'function') {
      desktop.addListener(handleResize);
    }
    window.addEventListener('resize', handleResize);
  }

  function initScrollSpy() {
    var ids = ['profile', 'about', 'stack', 'skills', 'contacts'];
    var sections = [];
    var links = [];

    ids.forEach(function (id) {
      var section = document.getElementById(id);
      if (section) sections.push(section);
      var matched = document.querySelectorAll(
        '.side-link[href$="#' + id + '"], .mobile-link[href$="#' + id + '"]'
      );
      Array.prototype.forEach.call(matched, function (link) {
        if (links.indexOf(link) === -1) links.push(link);
      });
    });

    if (!sections.length || !links.length) return;

    function linkSectionId(link) {
      var href = link.getAttribute('href') || '';
      return href.slice(href.lastIndexOf('#') + 1);
    }

    function setActive(id) {
      links.forEach(function (link) {
        var matches = linkSectionId(link) === id;
        link.classList.toggle('is-active', matches);
        if (matches) {
          link.setAttribute('aria-current', 'location');
        } else {
          link.removeAttribute('aria-current');
        }
      });
    }

    function update() {
      var root = document.documentElement;
      var scrollY = window.pageYOffset || root.scrollTop || 0;
      var viewport = window.innerHeight || root.clientHeight;
      var atBottom = scrollY + viewport >= root.scrollHeight - 2;
      var currentId = sections[0].id;

      if (atBottom) {
        currentId = sections[sections.length - 1].id;
      } else {
        var probe = scrollY + Math.min(viewport * 0.35, 240);
        sections.forEach(function (section) {
          var top = section.getBoundingClientRect().top + scrollY;
          if (top <= probe) currentId = section.id;
        });
      }

      setActive(currentId);
    }

    var ticking = false;
    function requestUpdate() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        ticking = false;
        update();
      });
    }

    window.addEventListener('scroll', requestUpdate, { passive: true });
    window.addEventListener('resize', requestUpdate);
    update();
  }

  function initCopyEmail() {
    var buttons = document.querySelectorAll('[data-copy]');
    Array.prototype.forEach.call(buttons, function (button) {
      var value = button.getAttribute('data-copy');
      if (!value) return;

      var scope = button.closest ? button.closest('.contact-card') : null;
      var status = scope
        ? scope.querySelector('[aria-live="polite"]')
        : document.querySelector('[aria-live="polite"]');
      var originalLabel = button.textContent;
      var resetTimer = null;
      var copied = false;

      function announce(message) {
        if (status) status.textContent = message;
      }

      function fallbackCopy() {
        var previous = document.activeElement;
        var textarea = document.createElement('textarea');
        textarea.value = value;
        textarea.setAttribute('readonly', '');
        textarea.setAttribute('aria-hidden', 'true');
        textarea.style.position = 'fixed';
        textarea.style.top = '0';
        textarea.style.left = '-9999px';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        textarea.setSelectionRange(0, value.length);

        var succeeded = false;
        try {
          succeeded = document.execCommand('copy') === true;
        } catch (error) {
          succeeded = false;
        }
        if (previous && previous !== document.body &&
            typeof previous.focus === 'function' &&
            document.contains(previous)) {
          previous.focus();
        } else {
          button.focus();
        }
        document.body.removeChild(textarea);
        return succeeded;
      }

      function scheduleStatusReset(message, restoreButton) {
        if (resetTimer) window.clearTimeout(resetTimer);
        resetTimer = window.setTimeout(function () {
          if (restoreButton) {
            button.textContent = originalLabel;
            copied = false;
          }
          if (status && status.textContent === message) {
            status.textContent = '';
          }
          resetTimer = null;
        }, 2000);
      }

      function showSuccess() {
        var message = 'Email copied to clipboard.';
        copied = true;
        button.textContent = 'copied';
        announce(message);
        scheduleStatusReset(message, true);
      }

      function showFailure() {
        var message = 'Copy failed. Email: ' + value;
        announce(message);
        scheduleStatusReset(message, false);
      }

      function copyValue() {
        if (copied) return;

        if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
          try {
            var result = navigator.clipboard.writeText(value);
            if (result && typeof result.then === 'function') {
              result.then(function () {
                showSuccess();
              }).catch(function () {
                if (fallbackCopy()) {
                  showSuccess();
                } else {
                  showFailure();
                }
              });
              return;
            }
            showSuccess();
            return;
          } catch (error) {
            // Synchronous clipboard failure falls through to the textarea fallback.
          }
        }

        if (fallbackCopy()) {
          showSuccess();
        } else {
          showFailure();
        }
      }

      button.addEventListener('click', copyValue);
    });
  }

  function initAboutMascot() {
    var copy = document.querySelector('.about-copy');
    var mascot = copy ? copy.querySelector('.about-mascot') : null;
    var last = copy ? copy.querySelector('p:last-of-type') : null;
    if (!copy || !mascot || !last) return;

    function align() {
      for (var i = 0; i < 8; i++) {
        var rect = mascot.getBoundingClientRect();
        var height = Math.max(140, last.getBoundingClientRect().bottom - rect.top);
        if (Math.abs(height - rect.height) < 0.5) break;
        mascot.style.height = height + 'px';
      }
    }

    align();
    window.addEventListener('load', align);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(align);
    }
    var timer = null;
    window.addEventListener('resize', function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(align, 100);
    });
  }

  function initCurrentYear() {
    var nodes = document.querySelectorAll('[data-current-year]');
    var year = String(new Date().getFullYear());
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].textContent = year;
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    initMobileMenu();
    initScrollSpy();
    initCopyEmail();
    initAboutMascot();
    initCurrentYear();
  });
})();
