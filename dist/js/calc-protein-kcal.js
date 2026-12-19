(function () {
  var input = document.querySelector("[data-protein-kcal-input]");
  if (!input) return;

  function set(name, value) {
    var nodes = document.querySelectorAll('[data-protein-kcal-out="' + name + '"]');
    for (var i = 0; i < nodes.length; i += 1) {
      nodes[i].textContent = value;
    }
  }

  function format(value) {
    return value.toLocaleString("en-GB", { maximumFractionDigits: 1 });
  }

  function update() {
    var grams = Number.parseFloat(input.value);
    var ok = Number.isFinite(grams) && grams > 0 && grams <= 1000;
    set("kcal", ok ? format(grams * 4) : "-");
    set("kj", ok ? format(grams * 17) : "-");
    input.setAttribute("aria-invalid", ok || input.value === "" ? "false" : "true");
  }

  input.addEventListener("input", update);
})();
