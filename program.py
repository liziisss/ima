==========================================================================
   MESTO. — Антикафе-коворкинг в Санкт-Петербурге
   Клиентская логика: шапка, мобильное меню, анимации, модалки, валидация.
   Вынесено из index.html для кэширования и поддерживаемости.
   ========================================================================== */
document.addEventListener('DOMContentLoaded', () => {
  /* ------------------------------------------------------------------------
     ДОСТУПНОСТЬ: БАЗОВЫЕ ССЫЛКИ И УТИЛИТЫ ФОКУСА
     ------------------------------------------------------------------------ */
  const headerEl = document.getElementById('site-header');
  const mainEl = document.getElementById('main-content');
  const footerEl = document.querySelector('.site-footer');
  const pageRegions = [headerEl, mainEl, footerEl];

  // Контейнер, внутри которого удерживается фокус (focus trap)
  let activeTrap = null;

  // Делает фоновые регионы инертными, пока открыто модальное окно
  function setPageInert(state) {
    pageRegions.forEach(el => {
      if (el) el.inert = state;
    });
  }

  // Возвращает список фокусируемых элементов внутри контейнера
  function getFocusable(container) {
    return Array.from(container.querySelectorAll(
      'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), ' +
      'textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )).filter(el => el.offsetParent !== null);
  }

  // Удерживает Tab / Shift+Tab внутри контейнера
  function trapFocus(container, e) {
    if (e.key !== 'Tab') return;

    const focusable = getFocusable(container);
    if (!focusable.length) return;

    const first = focusable[0];
    const last = focusable[focusable.length - 1];

    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  document.addEventListener('keydown', (e) => {
    if (activeTrap) trapFocus(activeTrap, e);
  });

  /* ------------------------------------------------------------------------
     1. ЛИПКАЯ ШАПКА И МОБИЛЬНОЕ БУРГЕР-МЕНЮ
     ------------------------------------------------------------------------ */
  const burgerBtn = document.getElementById('burger-btn');
  const mobileDrawer = document.getElementById('mobile-drawer');
  const mobileLinks = mobileDrawer.querySelectorAll('a, button');

  // Тень у шапки при прокрутке
  window.addEventListener('scroll', () => {
    headerEl.classList.toggle('scrolled', window.scrollY > 20);
  }, { passive: true });

  function toggleMobileMenu(forceState) {
    const isOpen = typeof forceState === 'boolean'
      ? forceState
      : !mobileDrawer.classList.contains('open');

    mobileDrawer.classList.toggle('open', isOpen);
    burgerBtn.setAttribute('aria-expanded', String(isOpen));
    burgerBtn.setAttribute('aria-label', isOpen ? 'Закрыть меню навигации' : 'Открыть меню навигации');

    // Удерживаем фокус внутри открытого мобильного меню
    if (isOpen) {
      activeTrap = mobileDrawer;
      setTimeout(() => {
        const firstLink = mobileDrawer.querySelector('a, button');
        if (firstLink) firstLink.focus();
      }, 60);
    } else if (activeTrap === mobileDrawer) {
      activeTrap = null;
    }
  }

  burgerBtn.addEventListener('click', () => toggleMobileMenu());

  // Закрываем мобильное меню при клике на любой пункт
  mobileLinks.forEach(item => {
    item.addEventListener('click', () => toggleMobileMenu(false));
  });

  /* ------------------------------------------------------------------------
     2. ПЛАВНАЯ АНИМАЦИЯ ПОЯВЛЕНИЯ БЛОКОВ (IntersectionObserver)
     ------------------------------------------------------------------------ */
  const revealElements = document.querySelectorAll('.reveal');

  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, {
      threshold: 0.12,
      rootMargin: '0px 0px -40px 0px'
    });

    revealElements.forEach(el => revealObserver.observe(el));
  } else {
    // Фолбэк для старых браузеров
    revealElements.forEach(el => el.classList.add('is-visible'));
  }

  /* ------------------------------------------------------------------------
     3. МОДАЛЬНОЕ ОКНО БРОНИРОВАНИЯ И ВАЛИДАЦИЯ ФОРМЫ
     ------------------------------------------------------------------------ */
  const bookingModal = document.getElementById('booking-modal');
  const openBookingBtns = document.querySelectorAll('[data-open-booking]');
  const closeBookingBtn = document.getElementById('close-booking-btn');
  const resetBookingBtn = document.getElementById('reset-booking-btn');

  const bookingForm = document.getElementById('booking-form');
  const formView = document.getElementById('booking-form-view');
  const successView = document.getElementById('booking-success-view');
  const bookingSummary = document.getElementById('booking-summary');

  const nameInput = document.getElementById('guest-name');
  const phoneInput = document.getElementById('guest-phone');
  const dateInput = document.getElementById('visit-date');
  const tariffSelect = document.getElementById('tariff-select');

  let lastFocusedElement = null;

  // Устанавливаем минимальную дату в календаре — сегодня
  function getTodayISO() {
    const now = new Date();
    const offset = now.getTimezoneOffset() * 60000;
    return new Date(now.getTime() - offset).toISOString().split('T')[0];
  }

  const todayISO = getTodayISO();
  dateInput.min = todayISO;
  dateInput.value = todayISO;

  // Открытие модального окна с опциональным предвыбором тарифа
  function openBookingModal(selectedTariff) {
    lastFocusedElement = document.activeElement;

    // Закрываем лайтбокс или мобильное меню, если они открыты
    closeLightbox();
    toggleMobileMenu(false);

    // Сброс к форме, если ранее была отправлена заявка
    formView.style.display = 'block';
    successView.classList.remove('visible');

    if (selectedTariff) {
      tariffSelect.value = selectedTariff;
    }

    bookingModal.classList.add('open');
    document.body.style.overflow = 'hidden';

    // Фоновые регионы становятся инертными, фокус удерживается в модалке
    setPageInert(true);
    activeTrap = bookingModal.querySelector('.modal-dialog');

    // Переводим фокус на первое поле для доступности
    setTimeout(() => nameInput.focus(), 60);
  }

  function closeBookingModal() {
    bookingModal.classList.remove('open');
    document.body.style.overflow = '';

    if (activeTrap === bookingModal.querySelector('.modal-dialog')) {
      activeTrap = null;
    }
    setPageInert(false);

    if (lastFocusedElement) {
      lastFocusedElement.focus();
    }
  }

  openBookingBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const tariff = btn.getAttribute('data-tariff');
      openBookingModal(tariff);
    });
  });

  closeBookingBtn.addEventListener('click', closeBookingModal);
  resetBookingBtn.addEventListener('click', () => {
    bookingForm.reset();
    dateInput.value = todayISO;
    closeBookingModal();
  });

  // Закрытие по клику на затемнённый фон
  bookingModal.addEventListener('click', (e) => {
    if (e.target === bookingModal) {
      closeBookingModal();
    }
  });

  // Удобное форматирование российского номера телефона при вводе
  phoneInput.addEventListener('input', (e) => {
    let digits = e.target.value.replace(/\D/g, '');
    if (!digits) {
      e.target.value = '';
      return;
    }
    if (digits[0] === '8' || digits[0] === '7') {
      digits = '7' + digits.slice(1);
    } else {
      digits = '7' + digits;
    }
    digits = digits.slice(0, 11);

    let formatted = '+7';
    if (digits.length > 1) formatted += ' (' + digits.slice(1, 4);
    if (digits.length >= 4) formatted += ') ' + digits.slice(4, 7);
    if (digits.length >= 7) formatted += '-' + digits.slice(7, 9);
    if (digits.length >= 9) formatted += '-' + digits.slice(9, 11);

    e.target.value = formatted;
    clearFieldError(phoneInput, 'error-phone');
  });

  // Вспомогательные функции валидации
  function setFieldError(input, errorId, isValid) {
    const errorEl = document.getElementById(errorId);
    input.classList.toggle('invalid', !isValid);
    input.setAttribute('aria-invalid', String(!isValid));
    errorEl.classList.toggle('visible', !isValid);
    return isValid;
  }

  function clearFieldError(input, errorId) {
    setFieldError(input, errorId, true);
  }

  nameInput.addEventListener('input', () => clearFieldError(nameInput, 'error-name'));
  dateInput.addEventListener('change', () => clearFieldError(dateInput, 'error-date'));

  // Обработка отправки формы бронирования
  bookingForm.addEventListener('submit', (e) => {
    e.preventDefault();

    const nameVal = nameInput.value.trim();
    const phoneDigits = phoneInput.value.replace(/\D/g, '');
    const dateVal = dateInput.value;

    const isNameValid = setFieldError(nameInput, 'error-name', nameVal.length >= 2);
    const isPhoneValid = setFieldError(phoneInput, 'error-phone', phoneDigits.length >= 10);
    const isDateValid = setFieldError(dateInput, 'error-date', Boolean(dateVal) && dateVal >= todayISO);

    if (!isNameValid) {
      nameInput.focus();
      return;
    }
    if (!isPhoneValid) {
      phoneInput.focus();
      return;
    }
    if (!isDateValid) {
      dateInput.focus();
      return;
    }

    // Форматируем дату в привычный вид ДД.ММ.ГГГГ
    const [year, month, day] = dateVal.split('-');
    const readableDate = `${day}.${month}.${year}`;

    bookingSummary.innerHTML = `
      <div><strong>Имя:</strong> ${escapeHTML(nameVal)}</div>
      <div><strong>Телефон:</strong> ${escapeHTML(phoneInput.value)}</div>
      <div><strong>Дата визита:</strong> ${readableDate}</div>
      <div><strong>Тариф:</strong> ${escapeHTML(tariffSelect.value)}</div>
    `;

    formView.style.display = 'none';
    successView.classList.add('visible');
    resetBookingBtn.focus();
  });

  function escapeHTML(str) {
    const entityMap = {
      '&': '\u0026amp;',
      '<': '\u0026lt;',
      '>': '\u0026gt;',
      '"': '\u0026quot;',
      "'": '\u0026#39;'
    };
    return str.replace(/[&<>"']/g, char => entityMap[char]);
  }

  /* ------------------------------------------------------------------------
     4. ЛАЙТБОКС ДЛЯ ГАЛЕРЕИ ИНТЕРЬЕРА
     ------------------------------------------------------------------------ */
  const lightboxModal = document.getElementById('lightbox-modal');
  const lightboxImg = document.getElementById('lightbox-img');
  const lightboxCaption = document.getElementById('lightbox-caption');
  const closeLightboxBtn = document.getElementById('close-lightbox-btn');
  const galleryItems = document.querySelectorAll('.gallery-item');

  function openLightbox(src, title) {
    lastFocusedElement = document.activeElement;
    lightboxImg.src = src;
    lightboxImg.alt = title;
    lightboxCaption.textContent = title;
    lightboxModal.classList.add('open');
    document.body.style.overflow = 'hidden';

    setPageInert(true);
    activeTrap = lightboxModal.querySelector('.modal-dialog');

    setTimeout(() => closeLightboxBtn.focus(), 50);
  }

  function closeLightbox() {
    if (!lightboxModal.classList.contains('open')) return;
    lightboxModal.classList.remove('open');
    document.body.style.overflow = '';
    lightboxImg.src = '';

    if (activeTrap === lightboxModal.querySelector('.modal-dialog')) {
      activeTrap = null;
    }
    setPageInert(false);

    if (lastFocusedElement) {
      lastFocusedElement.focus();
    }
  }

  galleryItems.forEach(item => {
    const triggerLightbox = () => {
      const src = item.getAttribute('data-lightbox-src');
      const title = item.getAttribute('data-lightbox-title');
      openLightbox(src, title);
    };

    item.addEventListener('click', triggerLightbox);
    item.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        triggerLightbox();
      }
    });
  });

  closeLightboxBtn.addEventListener('click', closeLightbox);
  lightboxModal.addEventListener('click', (e) => {
    if (e.target === lightboxModal) {
      closeLightbox();
    }
  });

  /* ------------------------------------------------------------------------
     5. ГЛОБАЛЬНАЯ ОБРАБОТКА КЛАВИШИ ESCAPE И ДЕМО-ССЫЛОК
     ------------------------------------------------------------------------ */
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (bookingModal.classList.contains('open')) closeBookingModal();
      if (lightboxModal.classList.contains('open')) closeLightbox();
      if (mobileDrawer.classList.contains('open')) toggleMobileMenu(false);
    }
  });

  // Информативное уведомление для ссылок-заглушек соцсетей
  const demoLinks = document.querySelectorAll('[data-demo-link]');
  const demoToast = document.getElementById('demo-toast');

  demoLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const label = link.getAttribute('data-demo-link');
      demoToast.textContent = `Демо-ссылка: здесь откроется ${label}`;
      clearTimeout(demoToast._timer);
      demoToast._timer = setTimeout(() => {
        demoToast.textContent = '';
      }, 4000);
    });
  });

  /* ------------------------------------------------------------------------
     6. АККОРДЕОН ЧАСТЫХ ВОПРОСОВ (FAQ)
     Раскрытие высоты обеспечивается CSS (grid-template-rows 0fr -> 1fr),
     поэтому длинные ответы отображаются целиком без обрезки.
     ------------------------------------------------------------------------ */
  const faqItems = document.querySelectorAll('.faq-item');

  faqItems.forEach(item => {
    const trigger = item.querySelector('.faq-trigger');
    if (!trigger) return;

    trigger.addEventListener('click', () => {
      const isOpen = item.classList.toggle('open');
      trigger.setAttribute('aria-expanded', String(isOpen));
    });
  });
});
