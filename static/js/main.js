/**
 * Veridian Motors - Client Scripting & Interactive Controls
 */

document.addEventListener('DOMContentLoaded', () => {

  // 1. CAPTCHA Dynamic Refresh
  const refreshCaptchaBtn = document.getElementById('btn-refresh-captcha');
  const captchaImg = document.getElementById('captcha-image-img');

  if (refreshCaptchaBtn && captchaImg) {
    refreshCaptchaBtn.addEventListener('click', (e) => {
      e.preventDefault();
      const originalText = refreshCaptchaBtn.innerHTML;
      refreshCaptchaBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
      refreshCaptchaBtn.disabled = true;

      fetch('/api/captcha-refresh/')
        .then(response => {
          if (!response.ok) throw new Error('Network error');
          return response.json();
        })
        .then(data => {
          if (data && data.image) {
            captchaImg.src = data.image;
          }
        })
        .catch(err => {
          console.error('Failed to refresh CAPTCHA:', err);
        })
        .finally(() => {
          refreshCaptchaBtn.innerHTML = originalText;
          refreshCaptchaBtn.disabled = false;
        });
    });
  }

  // 2. Interactive Finance Calculator (Car Detail Page)
  const depositRange = document.getElementById('finance-deposit-range');
  const termSelect = document.getElementById('finance-term-select');
  const vehiclePriceEl = document.getElementById('vehicle-base-price');
  const monthlyDisplay = document.getElementById('calc-monthly-payment');
  const depositDisplay = document.getElementById('calc-deposit-display');

  if (depositRange && termSelect && vehiclePriceEl && monthlyDisplay) {
    const basePrice = parseFloat(vehiclePriceEl.dataset.price) || 50000;

    function updateFinanceCalculation() {
      const deposit = parseFloat(depositRange.value);
      const months = parseInt(termSelect.value, 10) || 48;
      const annualRate = 0.069; // 6.9% APR
      const monthlyRate = annualRate / 12;

      const principal = Math.max(0, basePrice - deposit);

      let monthlyPayment = 0;
      if (principal > 0) {
        monthlyPayment = (principal * (monthlyRate * Math.pow(1 + monthlyRate, months))) /
                         (Math.pow(1 + monthlyRate, months) - 1);
      }

      if (depositDisplay) {
        depositDisplay.textContent = 'Rs. ' + deposit.toLocaleString();
      }

      monthlyDisplay.textContent = 'Rs. ' + Math.round(monthlyPayment).toLocaleString();
    }

    depositRange.addEventListener('input', updateFinanceCalculation);
    termSelect.addEventListener('change', updateFinanceCalculation);
    // Initial run
    updateFinanceCalculation();
  }

  // 3. Auto-dismiss Bootstrap alerts after 6 seconds
  const autoAlerts = document.querySelectorAll('.alert-dismissible');
  autoAlerts.forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) {
        bsAlert.close();
      }
    }, 6500);
  });

  // 4. Quick Clear Filters Button
  const clearFiltersBtn = document.getElementById('btn-clear-filters');
  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener('click', () => {
      window.location.href = window.location.pathname;
    });
  }

});

