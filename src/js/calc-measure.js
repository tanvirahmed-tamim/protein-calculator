(function () {
  var servingInput = document.querySelector('[data-measure-input="serving"]');
  var spoonInput = document.querySelector('[data-measure-input="spoon"]');
  var output = document.querySelector('[data-measure-out="spoons"]');
  var status = document.querySelector('[data-measure-status]');
  if (!servingInput || !spoonInput || !output) return;

  function update() {
    var serving = Number.parseFloat(servingInput.value);
    var spoon = Number.parseFloat(spoonInput.value);
    var servingOk = Number.isFinite(serving) && serving > 0 && serving <= 500;
    var spoonOk = Number.isFinite(spoon) && spoon > 0 && spoon <= 200;

    servingInput.setAttribute("aria-invalid", servingOk || servingInput.value === "" ? "false" : "true");
    spoonInput.setAttribute("aria-invalid", spoonOk || spoonInput.value === "" ? "false" : "true");

    if (!servingOk || !spoonOk) {
      output.textContent = "-";
      if (status) {
        status.textContent = servingInput.value === "" || spoonInput.value === ""
          ? "Enter the serving size from the label and your own grams per level tablespoon."
          : "Enter both values as positive numbers within the allowed range.";
      }
      return;
    }

    var spoons = serving / spoon;
    output.textContent = spoons.toLocaleString("en-GB", { maximumFractionDigits: 2 });
    if (status) {
      status.textContent = "Based on your own calibration: " + serving + " g divided by " + spoon + " g per level tablespoon.";
    }
  }

  servingInput.addEventListener("input", update);
  spoonInput.addEventListener("input", update);
})();
