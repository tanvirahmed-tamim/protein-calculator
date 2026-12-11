"use strict";

(function () {
  var dropdowns = Array.prototype.slice.call(
    document.querySelectorAll("[data-nav-dropdown]")
  );

  function setOpen(dropdown, open) {
    var trigger = dropdown.querySelector("[data-dropdown-trigger]");
    dropdown.classList.toggle("is-open", open);
    if (trigger) trigger.setAttribute("aria-expanded", open ? "true" : "false");
  }

  dropdowns.forEach(function (dropdown) {
    var trigger = dropdown.querySelector("[data-dropdown-trigger]");
    if (!trigger) return;

    trigger.addEventListener("click", function (event) {
      event.preventDefault();
      setOpen(dropdown, !dropdown.classList.contains("is-open"));
    });

    dropdown.addEventListener("mouseenter", function () {
      setOpen(dropdown, true);
    });

    dropdown.addEventListener("mouseleave", function () {
      if (!dropdown.contains(document.activeElement)) setOpen(dropdown, false);
    });

    dropdown.addEventListener("focusin", function (event) {
      if (event.target !== trigger) setOpen(dropdown, true);
    });

    dropdown.addEventListener("focusout", function (event) {
      if (!dropdown.contains(event.relatedTarget)) setOpen(dropdown, false);
    });

    dropdown.addEventListener("keydown", function (event) {
      if (event.key !== "Escape") return;
      setOpen(dropdown, false);
      trigger.focus();
    });
  });

  document.addEventListener("click", function (event) {
    dropdowns.forEach(function (dropdown) {
      if (!dropdown.contains(event.target)) setOpen(dropdown, false);
    });
  });

  var mobileMenus = Array.prototype.slice.call(
    document.querySelectorAll("[data-mobile-menu]")
  );

  mobileMenus.forEach(function (menu) {
    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) menu.removeAttribute("open");
    });

    menu.addEventListener("keydown", function (event) {
      if (event.key !== "Escape") return;
      menu.removeAttribute("open");
      var summary = menu.querySelector("summary");
      if (summary) summary.focus();
    });
  });
})();
