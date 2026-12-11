(function () {
  "use strict";

  var KG_PER_LB = 0.45359237;
  var KG_PER_STONE = 6.35029318;
  var CM_PER_INCH = 2.54;
  var LB_PER_KG = 2.2046226218;

  var nf0 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
  var nf1 = new Intl.NumberFormat("en-GB", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1
  });
  var nf2 = new Intl.NumberFormat("en-GB", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
  var gbp = new Intl.NumberFormat("en-GB", {
    style: "currency",
    currency: "GBP"
  });

  var ACTIVITY = {
    sedentary: { label: "Sedentary", multiplier: 1.2, position: 0.15 },
    light: { label: "Lightly active", multiplier: 1.375, position: 0.35 },
    moderate: { label: "Moderately active", multiplier: 1.55, position: 0.5 },
    high: { label: "Very active", multiplier: 1.725, position: 0.75 },
    athlete: { label: "Extra active", multiplier: 1.9, position: 0.95 }
  };

  var GOALS = {
    rni: { label: "UK RNI baseline", low: 0.75, high: 0.75 },
    maintain: { label: "Maintenance", low: 1.2, high: 1.6 },
    gain: { label: "Muscle gain", low: 1.6, high: 2.2 },
    cut: { label: "Fat loss / cut", low: 1.6, high: 2.4 },
    recomp: { label: "Body recomposition", low: 1.8, high: 2.4 }
  };

  function byId(root, id) {
    return root.querySelector("#" + id);
  }

  function checkedValue(root, name) {
    var input = root.querySelector('input[name="' + name + '"]:checked');
    return input ? input.value : null;
  }

  function readNum(el) {
    if (!el) return NaN;
    var value = Number.parseFloat(el.value);
    return Number.isFinite(value) ? value : NaN;
  }

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function fmt0(value) {
    return Number.isFinite(value) ? nf0.format(Math.round(value)) : "\u2014";
  }

  function fmt1(value) {
    return Number.isFinite(value) ? nf1.format(value) : "\u2014";
  }

  function fmt2(value) {
    return Number.isFinite(value) ? nf2.format(value) : "\u2014";
  }

  function fmtMoney(value) {
    return Number.isFinite(value) ? gbp.format(value) : "\u2014";
  }

  function inputValue(value, digits) {
    if (!Number.isFinite(value)) return "";
    var factor = Math.pow(10, digits || 1);
    return String(Math.round(value * factor) / factor);
  }

  function setOut(root, key, value) {
    var nodes = root.querySelectorAll('[data-out="' + key + '"]');
    for (var i = 0; i < nodes.length; i += 1) {
      nodes[i].textContent = value;
    }
  }

  function setHidden(root, key, hidden) {
    var nodes = root.querySelectorAll('[data-hide="' + key + '"]');
    for (var i = 0; i < nodes.length; i += 1) {
      nodes[i].hidden = hidden;
    }
  }

  function markInvalid(el, invalid) {
    if (!el) return;
    if (invalid) el.setAttribute("aria-invalid", "true");
    else el.removeAttribute("aria-invalid");
  }

  function kgToStLb(kg) {
    var totalLb = kg / KG_PER_LB;
    var stone = Math.floor(totalLb / 14);
    var pounds = totalLb - stone * 14;
    if (pounds >= 13.95) {
      stone += 1;
      pounds = 0;
    }
    return { stone: stone, pounds: pounds };
  }

  function stLbToKg(stone, pounds) {
    return (stone * 14 + pounds) * KG_PER_LB;
  }

  function cmToFtIn(cm) {
    var totalInches = cm / CM_PER_INCH;
    var feet = Math.floor(totalInches / 12);
    var inches = totalInches - feet * 12;
    if (inches >= 11.95) {
      feet += 1;
      inches = 0;
    }
    return { feet: feet, inches: inches };
  }

  function ftInToCm(feet, inches) {
    return (feet * 12 + inches) * CM_PER_INCH;
  }

  function formatStoneLb(kg) {
    if (!Number.isFinite(kg)) return "\u2014";
    var parts = kgToStLb(kg);
    return parts.stone + " st " + fmt1(parts.pounds) + " lb";
  }

  function mifflinStJeor(sex, kg, cm, age) {
    var base = 10 * kg + 6.25 * cm - 5 * age;
    return sex === "female" ? base - 161 : base + 5;
  }

  function showUnitPanels(form, group, unit) {
    var panels = form.querySelectorAll('[data-unit-panel^="' + group + '-"]');
    for (var i = 0; i < panels.length; i += 1) {
      panels[i].hidden = panels[i].getAttribute("data-unit-panel") !== group + "-" + unit;
    }
  }

  function onUnitChange(form, group, callback) {
    var radios = form.querySelectorAll('input[name="' + group + '-unit"]');
    for (var i = 0; i < radios.length; i += 1) {
      radios[i].addEventListener("change", function (event) {
        if (event.target.checked) callback(event.target.value);
      });
    }
  }

  function setupBodyUnits(form) {
    var weightUnit = checkedValue(form, "weight-unit") || "kg";
    var heightUnit = checkedValue(form, "height-unit") || "cm";

    var weightKg = byId(form, "weight-kg");
    var weightStone = byId(form, "weight-st");
    var weightPounds = byId(form, "weight-lb");
    var heightCm = byId(form, "height-cm");
    var heightFeet = byId(form, "height-ft");
    var heightInches = byId(form, "height-in");

    function getWeightKg() {
      if (weightUnit === "kg") return readNum(weightKg);
      return stLbToKg(readNum(weightStone), readNum(weightPounds));
    }

    function getHeightCm() {
      if (heightUnit === "cm") return readNum(heightCm);
      return ftInToCm(readNum(heightFeet), readNum(heightInches));
    }

    function syncPanels() {
      showUnitPanels(form, "weight", weightUnit);
      showUnitPanels(form, "height", heightUnit);
    }

    onUnitChange(form, "weight", function (next) {
      var kg = getWeightKg();
      weightUnit = next;
      if (Number.isFinite(kg) && kg > 0) {
        if (next === "kg") {
          if (weightKg) weightKg.value = inputValue(kg, 1);
        } else {
          var parts = kgToStLb(kg);
          if (weightStone) weightStone.value = String(parts.stone);
          if (weightPounds) weightPounds.value = inputValue(parts.pounds, 1);
        }
      }
      syncPanels();
    });

    onUnitChange(form, "height", function (next) {
      var cm = getHeightCm();
      heightUnit = next;
      if (Number.isFinite(cm) && cm > 0) {
        if (next === "cm") {
          if (heightCm) heightCm.value = inputValue(cm, 1);
        } else {
          var parts = cmToFtIn(cm);
          if (heightFeet) heightFeet.value = String(parts.feet);
          if (heightInches) heightInches.value = inputValue(parts.inches, 1);
        }
      }
      syncPanels();
    });

    form.addEventListener("reset", function () {
      window.setTimeout(function () {
        weightUnit = checkedValue(form, "weight-unit") || "kg";
        heightUnit = checkedValue(form, "height-unit") || "cm";
        syncPanels();
      }, 0);
    });

    syncPanels();

    return { getWeightKg: getWeightKg, getHeightCm: getHeightCm };
  }

  function setupTargetUnit(form) {
    var unit = checkedValue(form, "target-unit") || "kg";
    var perKg = byId(form, "target-per-kg");
    var perLb = byId(form, "target-per-lb");

    function getPerKg() {
      if (unit === "kg") return readNum(perKg);
      return readNum(perLb) * LB_PER_KG;
    }

    onUnitChange(form, "target", function (next) {
      var value = getPerKg();
      unit = next;
      if (Number.isFinite(value)) {
        if (next === "kg") {
          if (perKg) perKg.value = inputValue(value, 2);
        } else if (perLb) {
          perLb.value = inputValue(value * KG_PER_LB, 2);
        }
      }
      showUnitPanels(form, "target", next);
    });

    form.addEventListener("reset", function () {
      window.setTimeout(function () {
        unit = checkedValue(form, "target-unit") || "kg";
        showUnitPanels(form, "target", unit);
      }, 0);
    });

    showUnitPanels(form, "target", unit);

    return { getPerKg: getPerKg };
  }

  function scheduleUpdates(form, update) {
    var frame = 0;
    function schedule() {
      if (frame) return;
      frame = window.requestAnimationFrame(function () {
        frame = 0;
        update();
      });
    }
    form.addEventListener("input", schedule);
    form.addEventListener("change", schedule);
    form.addEventListener("submit", function (event) {
      event.preventDefault();
    });
    form.addEventListener("reset", function () {
      window.setTimeout(update, 0);
    });
    return schedule;
  }

  function initProtein(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var body = setupBodyUnits(form);
    var goalEl = byId(form, "goal");
    var activityEl = byId(form, "activity");
    var ageEl = byId(form, "age");
    var sexEl = byId(form, "sex");
    var context = root.querySelector("[data-context]");

    function update() {
      var kg = body.getWeightKg();
      var cm = body.getHeightCm();
      var weightOk = Number.isFinite(kg) && kg >= 30 && kg <= 300;
      var goal = goalEl ? goalEl.value : "maintain";
      var goalConfig = GOALS[goal] || GOALS.maintain;
      var activity = ACTIVITY[activityEl ? activityEl.value : "moderate"] || ACTIVITY.moderate;
      var age = readNum(ageEl);
      var sex = sexEl ? sexEl.value : "male";

      markInvalid(byId(form, "weight-kg"), !weightOk && !!(byId(form, "weight-kg") && byId(form, "weight-kg").value));

      if (!weightOk) {
        setOut(root, "protein-total", "\u2014");
        setOut(root, "protein-range", "\u2014");
        setOut(root, "protein-gkg", "\u2014");
        setOut(root, "protein-glb", "\u2014");
        setOut(root, "protein-rni", "\u2014");
        setOut(root, "protein-rni-diff", "\u2014");
        setOut(root, "protein-status", "Enter a weight between 30 and 300 kg.");
        setOut(root, "live-summary", "Enter a weight between 30 and 300 kilograms.");
        if (context) context.hidden = true;
        return;
      }

      var perKg;
      if (goal === "rni") {
        perKg = 0.75;
      } else {
        perKg = goalConfig.low + activity.position * (goalConfig.high - goalConfig.low);
      }

      var targetGrams = kg * perKg;
      var lowGrams = kg * goalConfig.low;
      var highGrams = kg * goalConfig.high;
      var rniGrams = kg * 0.75;
      var difference = Math.round((targetGrams / rniGrams - 1) * 100);

      setOut(root, "protein-total", fmt0(targetGrams));
      setOut(root, "protein-range", fmt0(lowGrams) + "\u2013" + fmt0(highGrams) + " g");
      setOut(root, "protein-gkg", fmt1(perKg));
      setOut(root, "protein-glb", fmt2(perKg * KG_PER_LB));
      setOut(root, "protein-rni", fmt0(rniGrams));
      setOut(
        root,
        "protein-rni-diff",
        goal === "rni" ? "baseline" : (difference >= 0 ? "+" : "") + difference + "% vs RNI"
      );
      setOut(
        root,
        "protein-status",
        fmt1(kg) + " kg \u00b7 " + goalConfig.label.toLowerCase() + " \u00b7 " + activity.label.toLowerCase()
      );
      setOut(
        root,
        "live-summary",
        "Daily protein target " + fmt0(targetGrams) + " grams, range " + fmt0(lowGrams) + " to " + fmt0(highGrams) + " grams. UK RNI " + fmt0(rniGrams) + " grams."
      );

      var heightOk = Number.isFinite(cm) && cm >= 120 && cm <= 230;
      var ageOk = Number.isFinite(age) && age >= 18 && age <= 100;
      var showContext = !!context && heightOk && ageOk;

      if (context) context.hidden = !showContext;
      if (showContext) {
        var bmi = kg / Math.pow(cm / 100, 2);
        var bmr = mifflinStJeor(sex, kg, cm, age);
        var tdee = bmr * activity.multiplier;
        setOut(root, "context-bmi", fmt1(bmi));
        setOut(root, "context-bmr", fmt0(bmr));
        setOut(root, "context-tdee", fmt0(tdee));
      }
    }

    scheduleUpdates(form, update);
    update();
  }

  function initBmi(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var body = setupBodyUnits(form);
    var ethnicityEl = byId(form, "ethnicity");
    var marker = root.querySelector("[data-bmi-marker]");
    var figure = root.querySelector("[data-bmi-figure]");
    var lowerNote = root.querySelector("[data-lower-note]");
    var caption = root.querySelector("[data-bmi-caption]");
    var bands = {
      under: root.querySelector('[data-bmi-band="under"]'),
      healthy: root.querySelector('[data-bmi-band="healthy"]'),
      over: root.querySelector('[data-bmi-band="over"]'),
      obese: root.querySelector('[data-bmi-band="obese"]')
    };
    var ticks = {
      healthy: root.querySelector('[data-bmi-tick="healthy"]'),
      over: root.querySelector('[data-bmi-tick="over"]')
    };

    function syncScale(lower) {
      var healthyTop = lower ? 23 : 25;
      var overTop = lower ? 27.5 : 30;
      var widths = {
        under: ((18.5 - 15) / 25) * 100,
        healthy: ((healthyTop - 18.5) / 25) * 100,
        over: ((overTop - healthyTop) / 25) * 100,
        obese: ((40 - overTop) / 25) * 100
      };
      Object.keys(bands).forEach(function (key) {
        if (bands[key]) bands[key].style.width = widths[key] + "%";
      });
      if (ticks.healthy) {
        ticks.healthy.style.left = ((healthyTop - 15) / 25) * 100 + "%";
        ticks.healthy.textContent = String(healthyTop);
      }
      if (ticks.over) {
        ticks.over.style.left = ((overTop - 15) / 25) * 100 + "%";
        ticks.over.textContent = String(overTop);
      }
      if (caption) {
        caption.textContent = lower
          ? "The marker shows where your BMI sits on a 15–40 scale. Lower thresholds are in use: healthy ends at 23 and overweight at 27.5."
          : "The marker shows where your BMI sits on a 15–40 scale. Standard adult boundaries are shown; lower thresholds move the healthy and overweight boundaries.";
      }
    }

    function update() {
      var kg = body.getWeightKg();
      var cm = body.getHeightCm();
      var weightOk = Number.isFinite(kg) && kg >= 30 && kg <= 300;
      var heightOk = Number.isFinite(cm) && cm >= 120 && cm <= 230;
      var lower = ethnicityEl ? ethnicityEl.value !== "standard" : false;
      var healthyMax = lower ? 23 : 25;
      var overweightMax = lower ? 27.5 : 30;

      markInvalid(byId(form, "height-cm"), !heightOk && !!(byId(form, "height-cm") && byId(form, "height-cm").value));
      markInvalid(byId(form, "weight-kg"), !weightOk && !!(byId(form, "weight-kg") && byId(form, "weight-kg").value));
      if (lowerNote) lowerNote.hidden = !lower;
      syncScale(lower);

      if (!weightOk || !heightOk) {
        setOut(root, "bmi-value", "\u2014");
        setOut(root, "bmi-category", "Enter your details");
        setOut(root, "bmi-description", "Add a valid height and weight to see your BMI category.");
        setOut(root, "bmi-range", "\u2014");
        setOut(root, "bmi-range-st", "\u2014");
        setOut(root, "bmi-difference", "\u2014");
        if (marker) marker.style.left = "0%";
        if (figure) figure.setAttribute("aria-label", "BMI scale. Enter your details to see where you sit.");
        setOut(root, "live-summary", "Enter a valid height and weight to calculate BMI.");
        return;
      }

      var bmiRaw = kg / Math.pow(cm / 100, 2);
      var bmi = Math.round(bmiRaw * 10) / 10;
      var category;
      var description;

      if (bmi < 18.5) {
        category = "Underweight";
        description = "Below the healthy weight range. Consider speaking to your GP for individual advice.";
      } else if (bmi < healthyMax) {
        category = "Healthy weight";
        description = lower
          ? "Within the lower healthy range used for this group."
          : "Within the standard healthy weight range for UK adults.";
      } else if (bmi < overweightMax) {
        category = "Overweight";
        description = "Above the healthy weight range for the selected thresholds.";
      } else {
        category = "Obese";
        description = "In the obese range for the selected thresholds. Consider speaking to a healthcare professional.";
      }

      var lowKg = 18.5 * Math.pow(cm / 100, 2);
      var highKg = (lower ? 22.9 : 24.9) * Math.pow(cm / 100, 2);
      var differenceText;
      if (kg < lowKg) differenceText = fmt1(lowKg - kg) + " kg below the range";
      else if (kg > highKg) differenceText = fmt1(kg - highKg) + " kg above the range";
      else differenceText = "Within the healthy range";

      setOut(root, "bmi-value", fmt1(bmi));
      setOut(root, "bmi-category", category);
      setOut(root, "bmi-description", description);
      setOut(root, "bmi-range", fmt1(lowKg) + "\u2013" + fmt1(highKg) + " kg");
      setOut(root, "bmi-range-st", formatStoneLb(lowKg) + " \u2013 " + formatStoneLb(highKg));
      setOut(root, "bmi-difference", differenceText);
      setOut(
        root,
        "live-summary",
        "BMI " + fmt1(bmi) + ", " + category + ". Healthy weight range " + fmt1(lowKg) + " to " + fmt1(highKg) + " kilograms."
      );

      var position = clamp(((bmi - 15) / 25) * 100, 0, 100);
      if (marker) marker.style.left = position + "%";
      if (figure) {
        figure.setAttribute(
          "aria-label",
          "BMI " + fmt1(bmi) + ", category " + category + ". The healthy range for your height is " + fmt1(lowKg) + " to " + fmt1(highKg) + " kilograms."
        );
      }
    }

    scheduleUpdates(form, update);
    update();
  }

  function initGoal(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var body = setupBodyUnits(form);
    var target = setupTargetUnit(form);
    var goalEl = byId(form, "goal");
    var sessionsEl = byId(form, "sessions");
    var mealsEl = byId(form, "meals");
    var rows = document.querySelectorAll("[data-meal-row]");

    function update() {
      var kg = body.getWeightKg();
      var weightOk = Number.isFinite(kg) && kg >= 30 && kg <= 300;
      var goal = GOALS[goalEl ? goalEl.value : "gain"] || GOALS.gain;
      var perKg = target.getPerKg();
      var targetOk = Number.isFinite(perKg) && perKg >= 0.5 && perKg <= 4;
      var meals = clamp(parseInt(mealsEl ? mealsEl.value : "4", 10) || 4, 3, 6);
      var sessions = readNum(sessionsEl);
      var sessionsOk = Number.isFinite(sessions) && sessions >= 0 && sessions <= 7;

      markInvalid(byId(form, "weight-kg"), !weightOk && !!(byId(form, "weight-kg") && byId(form, "weight-kg").value));
      markInvalid(byId(form, "target-per-kg"), !targetOk);

      if (!weightOk || !targetOk) {
        setOut(root, "goal-total", "\u2014");
        setOut(root, "goal-range", "\u2014");
        setOut(root, "goal-per-meal", "\u2014");
        setOut(root, "goal-per-meal-kg", "\u2014");
        setOut(root, "goal-recommended", "\u2014");
        setOut(root, "goal-status", "Enter a valid weight and a target between 0.5 and 4 g/kg.");
        setOut(root, "live-summary", "Enter a valid weight and target to calculate meal protein.");
        for (var i = 0; i < rows.length; i += 1) rows[i].hidden = i >= meals;
        return;
      }

      var total = kg * perKg;
      var low = kg * goal.low;
      var high = kg * goal.high;
      var perMeal = total / meals;
      var perMealKg = perKg / meals;

      setOut(root, "goal-total", fmt0(total));
      setOut(root, "goal-range", fmt0(low) + "\u2013" + fmt0(high) + " g");
      setOut(root, "goal-per-meal", fmt0(perMeal));
      setOut(root, "goal-per-meal-kg", fmt2(perMealKg));
      setOut(
        root,
        "goal-recommended",
        fmt2(goal.low) + "\u2013" + fmt2(goal.high) + " g/kg (" + fmt0(low) + "\u2013" + fmt0(high) + " g)"
      );
      setOut(root, "goal-status", fmt1(kg) + " kg \u00b7 " + goal.label.toLowerCase() + " \u00b7 " + meals + " meals/day");
      setOut(
        root,
        "live-summary",
        "Daily protein target " + fmt0(total) + " grams across " + meals + " meals, about " + fmt0(perMeal) + " grams per meal."
      );

      for (var j = 0; j < rows.length; j += 1) {
        var row = rows[j];
        row.hidden = j >= meals;
        var grams = row.querySelector("[data-meal-grams]");
        if (grams) grams.textContent = fmt0(perMeal);
      }

      var trainingNote;
      if (!sessionsOk) {
        trainingNote = "Add your weekly training sessions for a more tailored placement within the range.";
      } else if (sessions >= 5) {
        trainingNote = "With 5+ sessions per week, the upper half of the range is a sensible starting point.";
      } else if (sessions >= 3) {
        trainingNote = "With 3\u20134 sessions per week, the middle of the range is a practical starting point.";
      } else {
        trainingNote = "With 0\u20132 sessions per week, start near the lower half of the range and prioritise resistance training.";
      }
      setOut(root, "goal-training-note", trainingNote);

      var mealNote;
      if (perMeal < 20) {
        mealNote = "This is a small amount per meal. Spreading it over 4\u20136 meals may be easier to manage.";
      } else if (perMeal > 60) {
        mealNote = "This is a large amount per meal. Consider splitting it across 4\u20136 servings.";
      } else {
        mealNote = "A useful starting point: spread protein evenly and aim for roughly 20\u201340 g per meal.";
      }
      setOut(root, "goal-meal-note", mealNote);
    }

    scheduleUpdates(form, update);
    update();
  }

  function initFood(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var rows = root.querySelectorAll("[data-food-row]");

    function update() {
      var totalProtein = 0;
      var totalKcal = 0;
      var selected = 0;
      var meals = { breakfast: 0, lunch: 0, dinner: 0, snack: 0 };

      for (var i = 0; i < rows.length; i += 1) {
        var row = rows[i];
        var check = row.querySelector("[data-food-check]");
        var portionEl = row.querySelector("[data-food-portion]");
        var mealEl = row.querySelector("[data-food-meal]");
        var protein100 = Number.parseFloat(row.getAttribute("data-protein-100g"));
        var kcal100 = Number.parseFloat(row.getAttribute("data-kcal-100g"));
        var portion = clamp(readNum(portionEl), 0, 1000);
        var active = !!(check && check.checked) && Number.isFinite(portion);

        var protein = active ? (portion / 100) * protein100 : 0;
        var kcal = active ? (portion / 100) * kcal100 : 0;

        var proteinOut = row.querySelector("[data-row-protein]");
        var kcalOut = row.querySelector("[data-row-kcal]");
        if (proteinOut) proteinOut.textContent = active ? fmt1(protein) : "\u2014";
        if (kcalOut) kcalOut.textContent = active ? fmt0(kcal) : "\u2014";
        row.classList.toggle("opacity-60", !active);
        markInvalid(portionEl, !Number.isFinite(portion));

        if (active) {
          selected += 1;
          totalProtein += protein;
          totalKcal += kcal;
          var meal = mealEl ? mealEl.value : "snack";
          if (meals[meal] !== undefined) meals[meal] += protein;
        }
      }

      setOut(root, "food-total-protein", fmt1(totalProtein));
      setOut(root, "food-total-kcal", fmt0(totalKcal));
      setOut(root, "food-density", totalKcal > 0 ? fmt1((totalProtein / totalKcal) * 100) : "\u2014");
      setOut(root, "food-breakfast", fmt1(meals.breakfast));
      setOut(root, "food-lunch", fmt1(meals.lunch));
      setOut(root, "food-dinner", fmt1(meals.dinner));
      setOut(root, "food-snack", fmt1(meals.snack));
      setOut(
        root,
        "food-status",
        selected === 0
          ? "Tick a food to start building your day."
          : selected + " foods selected \u00b7 " + fmt1(totalProtein) + " g protein \u00b7 " + fmt0(totalKcal) + " kcal"
      );
      setOut(
        root,
        "live-summary",
        selected === 0
          ? "No foods selected."
          : selected + " foods selected. Total " + fmt1(totalProtein) + " grams protein and " + fmt0(totalKcal) + " kilocalories."
      );
    }

    scheduleUpdates(form, update);
    update();
  }

  function initMacro(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var kcalEl = byId(form, "kcal");
    var proteinEl = byId(form, "protein");
    var weightEl = byId(form, "macro-weight");
    var shareEl = byId(form, "carb-share");
    var errorEl = root.querySelector("[data-macro-error]");
    var warningEl = root.querySelector("[data-macro-warning]");
    var bars = {
      protein: root.querySelector('[data-bar="protein"]'),
      carbs: root.querySelector('[data-bar="carbs"]'),
      fat: root.querySelector('[data-bar="fat"]')
    };

    function setBar(key, percent) {
      if (!bars[key]) return;
      bars[key].style.width = clamp(percent, 0, 100) + "%";
    }

    function update() {
      var kcal = readNum(kcalEl);
      var protein = readNum(proteinEl);
      var weight = readNum(weightEl);
      var share = clamp(readNum(shareEl), 0, 100);
      var kcalOk = Number.isFinite(kcal) && kcal >= 800 && kcal <= 6000;
      var proteinOk = Number.isFinite(protein) && protein >= 0 && protein <= 500;
      var weightOk = Number.isFinite(weight) && weight >= 30 && weight <= 300;

      markInvalid(kcalEl, !kcalOk);
      markInvalid(proteinEl, !proteinOk);
      if (errorEl) errorEl.hidden = true;
      if (warningEl) warningEl.hidden = true;

      setOut(root, "carb-share", fmt0(share) + "%");
      setOut(root, "fat-share", fmt0(100 - share) + "%");

      for (var p = 0; p < presets.length; p += 1) {
        presets[p].setAttribute(
          "aria-pressed",
          parseInt(presets[p].getAttribute("data-preset"), 10) === share ? "true" : "false"
        );
      }

      if (!kcalOk || !proteinOk) {
        setOut(root, "macro-protein-g", "\u2014");
        setOut(root, "macro-carb-g", "\u2014");
        setOut(root, "macro-fat-g", "\u2014");
        setOut(root, "macro-protein-kcal", "\u2014");
        setOut(root, "macro-carb-kcal", "\u2014");
        setOut(root, "macro-fat-kcal", "\u2014");
        setOut(root, "macro-protein-pct", "\u2014");
        setOut(root, "macro-carb-pct", "\u2014");
        setOut(root, "macro-fat-pct", "\u2014");
        setOut(root, "macro-status", "Enter a calorie target between 800 and 6,000 kcal and protein between 0 and 500 g.");
        setOut(root, "macro-perkg", "\u2014");
        setOut(root, "macro-total-label", "\u2014");
        setOut(root, "macro-remaining", "\u2014");
        setOut(
          root,
          "macro-caption",
          "Enter a valid calorie target and protein amount to see the split."
        );
        setBar("protein", 0);
        setBar("carbs", 0);
        setBar("fat", 0);
        return;
      }

      var proteinKcal = protein * 4;

      if (proteinKcal > kcal) {
        markInvalid(proteinEl, true);
        if (errorEl) {
          errorEl.hidden = false;
          errorEl.textContent =
            "Protein alone supplies " + fmt0(proteinKcal) + " kcal, which is more than your " + fmt0(kcal) + " kcal target. Lower protein or raise calories.";
        }
        setOut(root, "macro-protein-g", fmt0(protein));
        setOut(root, "macro-protein-kcal", fmt0(proteinKcal));
        setOut(root, "macro-protein-pct", "100+");
        setOut(root, "macro-carb-g", "\u2014");
        setOut(root, "macro-fat-g", "\u2014");
        setOut(root, "macro-carb-kcal", "\u2014");
        setOut(root, "macro-fat-kcal", "\u2014");
        setOut(root, "macro-carb-pct", "\u2014");
        setOut(root, "macro-fat-pct", "\u2014");
        setOut(root, "macro-status", "Protein exceeds the calorie target.");
        setOut(root, "macro-perkg", weightOk ? fmt2(protein / weight) : "\u2014");
        setOut(root, "macro-total-label", fmt0(kcal) + " kcal");
        setOut(root, "macro-remaining", "\u2014");
        setOut(
          root,
          "macro-caption",
          "Protein alone supplies " + fmt0(proteinKcal) + " kcal, which is more than the " + fmt0(kcal) + " kcal target."
        );
        setBar("protein", 100);
        setBar("carbs", 0);
        setBar("fat", 0);
        return;
      }

      var remaining = kcal - proteinKcal;
      var carbKcal = remaining * (share / 100);
      var fatKcal = remaining - carbKcal;
      var carbs = carbKcal / 4;
      var fat = fatKcal / 9;
      var proteinPct = (proteinKcal / kcal) * 100;
      var carbPct = (carbKcal / kcal) * 100;
      var fatPct = (fatKcal / kcal) * 100;

      setOut(root, "macro-protein-g", fmt0(protein));
      setOut(root, "macro-carb-g", fmt0(carbs));
      setOut(root, "macro-fat-g", fmt0(fat));
      setOut(root, "macro-protein-kcal", fmt0(proteinKcal));
      setOut(root, "macro-carb-kcal", fmt0(carbKcal));
      setOut(root, "macro-fat-kcal", fmt0(fatKcal));
      setOut(root, "macro-protein-pct", fmt0(proteinPct));
      setOut(root, "macro-carb-pct", fmt0(carbPct));
      setOut(root, "macro-fat-pct", fmt0(fatPct));
      setOut(root, "macro-perkg", weightOk ? fmt2(protein / weight) : "\u2014");
      setOut(root, "macro-status", fmt0(kcal) + " kcal target \u00b7 " + fmt0(protein) + " g protein");
      setOut(root, "macro-total-label", fmt0(kcal) + " kcal");
      setOut(root, "macro-remaining", fmt0(remaining) + " kcal");
      setOut(
        root,
        "live-summary",
        "Protein " + fmt0(protein) + " grams, carbohydrate " + fmt0(carbs) + " grams, fat " + fmt0(fat) + " grams."
      );
      setOut(
        root,
        "macro-caption",
        "Protein " + fmt0(proteinPct) + "%, carbohydrate " + fmt0(carbPct) + "%, fat " + fmt0(fatPct) + "% of " + fmt0(kcal) + " kcal."
      );

      setBar("protein", proteinPct);
      setBar("carbs", carbPct);
      setBar("fat", fatPct);

      var notes = [];
      if (fatKcal < kcal * 0.2) notes.push("Fat is below 20% of calories; consider a higher fat share.");
      if (weightOk && protein / weight < 1.2) notes.push("Protein is below 1.2 g/kg; check whether this suits your goal.");
      if (notes.length && warningEl) {
        warningEl.hidden = false;
        warningEl.textContent = notes.join(" ");
      }
    }

    var presets = root.querySelectorAll("[data-preset]");
    for (var i = 0; i < presets.length; i += 1) {
      presets[i].addEventListener("click", function (event) {
        var button = event.currentTarget;
        if (shareEl) {
          shareEl.value = button.getAttribute("data-preset");
          shareEl.dispatchEvent(new Event("input", { bubbles: true }));
        }
        for (var j = 0; j < presets.length; j += 1) {
          presets[j].setAttribute("aria-pressed", presets[j] === button ? "true" : "false");
        }
      });
    }

    scheduleUpdates(form, update);
    update();
  }

  function initTdee(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var body = setupBodyUnits(form);
    var sexEl = byId(form, "sex");
    var ageEl = byId(form, "age");
    var activityEl = byId(form, "activity");
    var adjustmentEl = byId(form, "adjustment");

    function update() {
      var kg = body.getWeightKg();
      var cm = body.getHeightCm();
      var age = readNum(ageEl);
      var sex = sexEl ? sexEl.value : "male";
      var activity = ACTIVITY[activityEl ? activityEl.value : "moderate"] || ACTIVITY.moderate;
      var adjustment = Number.parseFloat(adjustmentEl ? adjustmentEl.value : "0");
      if (!Number.isFinite(adjustment)) adjustment = 0;

      var weightOk = Number.isFinite(kg) && kg >= 30 && kg <= 300;
      var heightOk = Number.isFinite(cm) && cm >= 120 && cm <= 230;
      var ageOk = Number.isFinite(age) && age >= 18 && age <= 100;

      markInvalid(byId(form, "weight-kg"), !weightOk && !!(byId(form, "weight-kg") && byId(form, "weight-kg").value));
      markInvalid(byId(form, "height-cm"), !heightOk && !!(byId(form, "height-cm") && byId(form, "height-cm").value));
      markInvalid(ageEl, !ageOk);

      if (!weightOk || !heightOk || !ageOk) {
        setOut(root, "tdee-bmr", "\u2014");
        setOut(root, "tdee-maintenance", "\u2014");
        setOut(root, "tdee-target", "\u2014");
        setOut(root, "tdee-protein-range", "\u2014");
        setOut(root, "tdee-protein-target", "\u2014");
        setOut(root, "tdee-weekly", "\u2014");
        setOut(root, "tdee-status", "Enter a valid age, height and weight to see your estimate.");
        setOut(root, "tdee-multiplier", "\u2014");
        setHidden(root, "tdee-warning", true);
        return;
      }

      var bmr = mifflinStJeor(sex, kg, cm, age);
      var tdee = bmr * activity.multiplier;
      var target = tdee + adjustment;
      var changeKg = (adjustment * 7) / 7700;

      var proteinConfig = adjustment < 0 ? GOALS.cut : adjustment > 0 ? GOALS.gain : GOALS.maintain;
      var proteinPerKg = (proteinConfig.low + proteinConfig.high) / 2;
      var proteinLow = proteinConfig.low * kg;
      var proteinHigh = proteinConfig.high * kg;
      var proteinTarget = proteinPerKg * kg;

      setOut(root, "tdee-bmr", fmt0(bmr));
      setOut(root, "tdee-maintenance", fmt0(tdee));
      setOut(root, "tdee-target", fmt0(target));
      setOut(root, "tdee-multiplier", "BMR \u00d7 " + activity.multiplier.toFixed(3).replace(/0$/, "") + " \u00b7 " + activity.label.toLowerCase());
      setOut(root, "tdee-protein-range", fmt0(proteinLow) + "\u2013" + fmt0(proteinHigh) + " g");
      setOut(root, "tdee-protein-target", fmt0(proteinTarget) + " g");
      setOut(root, "tdee-status", fmt1(kg) + " kg \u00b7 " + (sex === "female" ? "female" : "male") + " \u00b7 age " + fmt0(age));
      setOut(
        root,
        "live-summary",
        "BMR " + fmt0(bmr) + " kilocalories. Maintenance " + fmt0(tdee) + " calories. Target " + fmt0(target) + " calories. Protein " + fmt0(proteinLow) + " to " + fmt0(proteinHigh) + " grams."
      );

      if (adjustment === 0) {
        setOut(root, "tdee-weekly", "Weight held steady");
      } else {
        var sign = changeKg > 0 ? "+" : "\u2212";
        setOut(
          root,
          "tdee-weekly",
          sign + fmt1(Math.abs(changeKg)) + " kg (" + sign + fmt1(Math.abs(changeKg) / KG_PER_LB) + " lb) per week"
        );
      }

      setHidden(root, "tdee-warning", target >= 1200);
      if (target < 1200) {
        setOut(root, "tdee-warning", "This calorie target is very low. Consider professional advice before using it.");
      }
    }

    scheduleUpdates(form, update);
    update();
  }

  function initScoop(root) {
    var form = root.querySelector("form");
    if (!form) return;
    var remainingEl = byId(form, "remaining");
    var scoopEl = byId(form, "scoop-size");
    var proteinEl = byId(form, "protein-per-scoop");
    var priceEl = byId(form, "price");
    var servingsEl = byId(form, "servings");
    var products = form.querySelectorAll('input[name="product"]');
    var costNoteEl = root.querySelector("[data-cost-note]");

    function applyProduct(product) {
      if (!product) return;
      if (scoopEl) scoopEl.value = product.getAttribute("data-scoop-g");
      if (proteinEl) proteinEl.value = product.getAttribute("data-protein");
      if (priceEl) priceEl.value = product.getAttribute("data-price");
      if (servingsEl) servingsEl.value = product.getAttribute("data-servings");
      schedule();
    }

    var schedule = scheduleUpdates(form, function () {
      update();
    });

    for (var i = 0; i < products.length; i += 1) {
      products[i].addEventListener("change", function (event) {
        if (event.target.checked) applyProduct(event.target);
      });
    }

    function update() {
      var remaining = readNum(remainingEl);
      var scoopSize = readNum(scoopEl);
      var proteinPerScoop = readNum(proteinEl);
      var price = readNum(priceEl);
      var servings = readNum(servingsEl);
      var remainingOk = Number.isFinite(remaining) && remaining >= 0 && remaining <= 500;
      var proteinOk = Number.isFinite(proteinPerScoop) && proteinPerScoop > 0 && proteinPerScoop <= 100;
      var sizeOk = Number.isFinite(scoopSize) && scoopSize > 0 && scoopSize <= 200;
      var priceOk = Number.isFinite(price) && price >= 0;
      var servingsOk = Number.isFinite(servings) && servings > 0;

      markInvalid(remainingEl, !remainingOk);
      markInvalid(proteinEl, !proteinOk);
      markInvalid(scoopEl, !sizeOk);

      if (!remainingOk || !proteinOk || !sizeOk) {
        setOut(root, "scoop-exact", "\u2014");
        setOut(root, "scoop-rounded", "\u2014");
        setOut(root, "scoop-protein", "\u2014");
        setOut(root, "scoop-extra", "\u2014");
        setOut(root, "scoop-cost-serving", "\u2014");
        setOut(root, "scoop-cost-25", "\u2014");
        setOut(root, "scoop-cost-gap", "\u2014");
        setOut(root, "scoop-status", "Enter a remaining protein amount, scoop size and protein per scoop.");
        setOut(root, "scoop-note", "");
        return;
      }

      var exact = remaining / proteinPerScoop;
      var rounded = Math.max(0, Math.ceil(exact - 1e-9));
      var delivered = rounded * proteinPerScoop;
      var extra = delivered - remaining;
      var costPerServing = priceOk && servingsOk ? price / servings : NaN;
      var costPer25 = Number.isFinite(costPerServing) ? (costPerServing * 25) / proteinPerScoop : NaN;
      var costGap = Number.isFinite(costPerServing) ? exact * costPerServing : NaN;
      var selected = form.querySelector('input[name="product"]:checked');
      var productName = selected ? selected.getAttribute("data-name") : "your supplement";

      setOut(root, "scoop-exact", fmt1(exact));
      setOut(root, "scoop-rounded", fmt0(rounded));
      setOut(root, "scoop-protein", fmt1(delivered));
      setOut(root, "scoop-extra", fmt1(extra));
      setOut(root, "scoop-cost-serving", fmtMoney(costPerServing));
      setOut(root, "scoop-cost-25", fmtMoney(costPer25));
      setOut(root, "scoop-cost-gap", fmtMoney(costGap));
      setOut(
        root,
        "scoop-status",
        "For " + fmt1(remaining) + " g remaining, use " + fmt0(rounded) + (rounded === 1 ? " scoop" : " scoops") + " of " + productName.toLowerCase() + "."
      );
      setOut(root, "live-summary", fmt0(rounded) + " scoops provide " + fmt1(delivered) + " grams of protein.");
      setOut(
        root,
        "scoop-note",
        exact > 2
          ? "That is more than two servings. Consider splitting the gap across two or three servings."
          : "Round up to the nearest whole scoop to cover the gap."
      );
      if (costNoteEl) {
        costNoteEl.textContent = Number.isFinite(costPerServing)
          ? "Costs are illustrative and use the price and serving count you entered."
          : "Add a tub price and servings per tub to see costs.";
      }
    }

    update();
  }

  var PAGES = {
    protein: initProtein,
    bmi: initBmi,
    goal: initGoal,
    food: initFood,
    macro: initMacro,
    tdee: initTdee,
    scoop: initScoop
  };

  var roots = document.querySelectorAll("[data-calculator]");
  for (var i = 0; i < roots.length; i += 1) {
    var init = PAGES[roots[i].getAttribute("data-calculator")];
    if (init) init(roots[i]);
  }
})();
