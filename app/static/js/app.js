/* VT Homestay — Client-side UI Helpers (Modals, Dropdowns, Toast, Stars) */

document.addEventListener("DOMContentLoaded", () => {
  // Role switcher dropdown
  const roleBtn = document.getElementById("roleSwitcherBtn");
  const roleMenu = document.getElementById("roleSwitcherMenu");
  if (roleBtn && roleMenu) {
    roleBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      roleMenu.classList.toggle("open");
    });
    document.addEventListener("click", () => roleMenu.classList.remove("open"));
  }

  // Modal open/close triggers
  document.querySelectorAll("[data-modal-open]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.getAttribute("data-modal-open");
      const modal = document.getElementById(id);
      if (modal) {
        // Optional payload binding (e.g., booking ID / homestay name)
        const bookingId = btn.getAttribute("data-booking-id");
        const homestayName = btn.getAttribute("data-homestay-name");
        const amount = btn.getAttribute("data-amount");
        if (bookingId) {
          modal.querySelectorAll("[data-bind-booking-id]").forEach((el) => {
            if (el.tagName === "INPUT") el.value = bookingId;
            else el.textContent = bookingId;
          });
        }
        if (homestayName) {
          modal.querySelectorAll("[data-bind-homestay]").forEach((el) => {
            el.textContent = homestayName;
          });
        }
        if (amount) {
          modal.querySelectorAll("[data-bind-amount]").forEach((el) => {
            el.textContent = amount;
          });
        }
        modal.classList.add("open");
      }
    });
  });

  document.querySelectorAll("[data-modal-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const modal = btn.closest(".modal-backdrop");
      if (modal) modal.classList.remove("open");
    });
  });

  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) backdrop.classList.remove("open");
    });
  });

  // Star rating picker (M17b)
  document.querySelectorAll(".star-picker").forEach((picker) => {
    const input = document.getElementById(picker.getAttribute("data-target"));
    const stars = picker.querySelectorAll("span");
    const render = (val) => {
      stars.forEach((s, idx) => s.classList.toggle("filled", idx < val));
      if (input) input.value = val;
    };
    render(Number(input?.value || 5));
    stars.forEach((star, idx) => {
      star.addEventListener("click", () => render(idx + 1));
    });
  });

  // Show flash toast from query string (?msg=...)
  const params = new URLSearchParams(window.location.search);
  const msg = params.get("msg");
  if (msg) showToast(msg);
});

function showToast(message) {
  let toast = document.getElementById("vtToast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "vtToast";
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 3200);
}
