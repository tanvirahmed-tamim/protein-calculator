(function () {
  var input = document.querySelector("[data-chart-input]");
  if (!input) return;
  var rows = {};
  var ready = false;
  var status = document.querySelector("[data-chart-status]");

  function set(name, value) {
    var nodes = document.querySelectorAll('[data-chart-out="' + name + '"]');
    for (var i = 0; i < nodes.length; i += 1) {
      nodes[i].textContent = value;
    }
  }

  function setAll(placeholders) {
    var names = ["stones", "rni", "active", "training", "upper", "upper220"];
    for (var i = 0; i < names.length; i += 1) {
      set(names[i], placeholders);
    }
  }

  function update() {
    if (!ready) return;
    var kg = Number.parseInt(input.value, 10);
    if (!Number.isFinite(kg) || kg < 40 || kg > 150) {
      setAll("-");
      if (status) status.textContent = "Enter a whole weight from 40 to 150 kg.";
      return;
    }
    var row = rows[String(kg)];
    if (!row) return;
    set("stones", row.stones);
    set("rni", row.rni + " g");
    set("active", row.active + " g");
    set("training", row.training + " g");
    set("upper", row.upper + " g");
    set("upper220", row.upper220 + " g");
    if (status) status.textContent = kg + " kg is about " + row.stones + ".";
  }

  input.addEventListener("input", update);

  fetch("../data/protein-by-weight-uk.csv")
    .then(function (response) {
      if (!response.ok) throw new Error("lookup failed");
      return response.text();
    })
    .then(function (text) {
      var lines = text.trim().split(/\r?\n/);
      for (var i = 1; i < lines.length; i += 1) {
        var cells = lines[i].split(",");
        if (cells.length < 7) continue;
        rows[cells[0].trim()] = {
          stones: cells[1].trim(),
          rni: cells[2].trim(),
          active: cells[3].trim(),
          training: cells[4].trim(),
          upper: cells[5].trim(),
          upper220: cells[6].trim()
        };
      }
      ready = true;
      update();
    })
    .catch(function () {
      if (status) status.textContent = "The live lookup could not load. The tables on this page still work.";
    });
})();
