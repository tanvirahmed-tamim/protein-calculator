(function () {
  var input = document.querySelector("[data-tdee-input]");
  if (!input) return;
  var multipliers = {
    sedentary: 1.2,
    light: 1.375,
    moderate: 1.55,
    very: 1.725,
    extra: 1.9
  };

  function set(name, value) {
    var nodes = document.querySelectorAll('[data-tdee-out="' + name + '"]');
    for (var i = 0; i < nodes.length; i += 1) {
      nodes[i].textContent = value;
    }
  }

  function update() {
    var bmr = Number.parseFloat(input.value);
    var ok = Number.isFinite(bmr) && bmr >= 500 && bmr <= 6000;
    var keys = Object.keys(multipliers);
    for (var i = 0; i < keys.length; i += 1) {
      var key = keys[i];
      set(key, ok ? Math.round(bmr * multipliers[key]).toLocaleString("en-GB") : "-");
    }
    input.setAttribute("aria-invalid", ok || input.value === "" ? "false" : "true");
  }

  input.addEventListener("input", update);
})();
