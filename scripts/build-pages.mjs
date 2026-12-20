import { readFileSync, writeFileSync, existsSync, copyFileSync, mkdirSync, rmSync } from "node:fs";
import { dirname, posix, resolve } from "node:path";

const SITE = "https://proteincalculator.uk";
const BRAND = "proteincalculator.uk";
const EMAIL = "hello@proteincalculator.uk";
const PUBLISHED = "2026-11-01";
const MODIFIED = "2026-12-11";
const UPDATED_LABEL = "11 December 2026";
const OG_IMAGE = `${SITE}/og-image.png`;

const MONTH_NAMES = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December"
];

function formatDateLabel(iso) {
  const [year, month, day] = iso.split("-").map(Number);
  return `${day} ${MONTH_NAMES[month - 1]} ${year}`;
}

const calculators = [
  {
    slug: "",
    file: "index.html",
    name: "Daily protein calculator",
    short: "Daily protein",
    desc: "Estimate a daily protein target from weight, activity and goal.",
    icon: "01"
  },
  {
    slug: "goal-protein-calculator",
    file: "goal-protein-calculator.html",
    name: "Goal protein calculator",
    short: "Goal protein",
    desc: "Plan protein for muscle gain, fat loss or body recomposition.",
    icon: "02"
  },
  {
    slug: "food-protein-calculator",
    file: "food-protein-calculator.html",
    name: "Food protein counter",
    short: "Food protein",
    desc: "Add common UK foods and see protein by meal.",
    icon: "03"
  },
  {
    slug: "calorie-protein-calculator",
    file: "calorie-protein-calculator.html",
    name: "Macro split calculator",
    short: "Macro split",
    desc: "Turn calories and protein into grams of carbs and fat.",
    icon: "04"
  },
  {
    slug: "tdee-calculator",
    file: "tdee-calculator.html",
    name: "TDEE and deficit calculator",
    short: "TDEE",
    desc: "Estimate maintenance, deficit and surplus calories.",
    icon: "05"
  },
  {
    slug: "bmi-calculator",
    file: "bmi-calculator.html",
    name: "BMI calculator",
    short: "BMI",
    desc: "NHS categories plus lower ethnic-specific thresholds.",
    icon: "06"
  },
  {
    slug: "protein-scoop-calculator",
    file: "protein-scoop-calculator.html",
    name: "Scoop and supplement cost calculator",
    short: "Scoop cost",
    desc: "Convert a protein gap into scoops and cost per serving.",
    icon: "07"
  }
];

const calculatorBySlug = new Map(calculators.map((item) => [item.slug, item]));

const knowledge = [
  "Daily protein intake",
  "Reference Nutrient Intake",
  "Muscle protein synthesis",
  "Body mass index",
  "Basal metabolic rate",
  "Total Daily Energy Expenditure",
  "Macronutrients",
  "Whey protein",
  "Plant protein",
  "UK dietary guidance",
  "Healthy eating",
  "Weight management"
];

const pages = [
  {
    file: "index.html",
    slug: "",
    title: "Free Protein Calculator UK | How Much Protein Do You Need?",
    description:
      "Free protein calculator UK: get a daily protein target in kg or st/lb, compare it with the UK RNI. No sign-up, no account.",
    ogTitle: "Free Protein Calculator UK",
    ogDescription:
      "Get a daily protein target in kg or st/lb, compare it with the UK Reference Nutrient Intake and see what it means in real meals.",
    nav: "calculators",
    kind: "calculator",
    appKey: "index",
    modified: "2026-12-19",
    breadcrumb: [{ name: "Home" }],
    about: ["Daily protein intake", "Reference Nutrient Intake", "Protein requirements"],
    mentions: ["Muscle protein synthesis", "Body weight", "Physical activity"],
    keywords:
      "free protein calculator, daily protein calculator, UK protein intake, protein RNI, how much protein, protein calculator UK",
    quickAnswer:
      "The UK Reference Nutrient Intake for protein is 0.75 g per kg of body weight per day. That is about 56 g for a 75 kg adult. Active adults who want to build or keep muscle often use 1.2 to 2.2 g/kg, while a fat-loss phase may sit around 1.6 to 2.4 g/kg. This free protein calculator turns your weight, activity level and goal into a practical daily target.",
    howTo: [
      "Enter your weight in kilograms or stones and pounds.",
      "Choose the activity level that best matches a normal week.",
      "Pick a goal, such as maintenance, muscle gain or fat loss.",
      "Read your daily target, the UK RNI comparison and the meal examples."
    ]
  },
  {
    file: "goal-protein-calculator.html",
    slug: "goal-protein-calculator",
    title: "Protein Calculator for Muscle Gain, Fat Loss and Recomp | UK",
    description:
      "Set a protein target for muscle gain, fat loss or body recomposition, then split it across three to six meals with practical UK portion ideas.",
    ogTitle: "Goal and Body Recomposition Protein Calculator",
    ogDescription:
      "Protein targets for muscle gain, fat loss and body recomposition, with UK units and meal ideas.",
    nav: "calculators",
    kind: "calculator",
    appKey: "goal-protein-calculator",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "Goal protein calculator" }
    ],
    about: ["Protein for muscle gain", "Protein during fat loss", "Body recomposition"],
    mentions: ["Energy balance", "Resistance training", "Meal planning"],
    keywords:
      "goal protein calculator, muscle gain protein, fat loss protein, body recomposition protein UK",
    quickAnswer:
      "A common starting range is 1.6 to 2.2 g of protein per kg of body weight per day for muscle gain, 1.6 to 2.4 g/kg during a fat-loss phase, and 1.8 to 2.4 g/kg for body recomposition. The total for the day matters most. Splitting it across three to six meals can make the target easier to hit.",
    howTo: [
      "Enter your current body weight.",
      "Choose muscle gain, fat loss or body recomposition.",
      "Set how many meals you eat in a day.",
      "Use the per-meal target and UK food examples to plan the day."
    ]
  },
  {
    file: "food-protein-calculator.html",
    slug: "food-protein-calculator",
    title: "UK Food Protein Counter: Protein and Calories by Meal",
    description:
      "Add common UK foods and portions to total your protein and calories, with breakfast, lunch, dinner and snack subtotals.",
    ogTitle: "UK Food and Meal Protein Counter",
    ogDescription:
      "Tick common UK foods, adjust portions and see protein and calorie totals by meal.",
    nav: "calculators",
    kind: "calculator",
    appKey: "food-protein-calculator",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "Food protein counter" }
    ],
    about: ["Protein in food", "Food composition", "Meal planning"],
    mentions: ["Chicken breast", "Eggs", "Lentils", "Greek yoghurt", "Tofu"],
    keywords:
      "food protein calculator, UK protein counter, protein per meal, protein foods UK, calorie counter",
    quickAnswer:
      "Most people reach a daily protein target by putting a protein source at each main meal. As a rough guide, a palm-sized portion of chicken, fish or tofu gives 25 to 35 g, two eggs give about 12 g, a 150 g pot of Greek yoghurt gives around 15 g, and a 400 g tin of lentils gives about 36 g. Use the counter to add your own portions and see the meal totals.",
    howTo: [
      "Tick the foods you have eaten.",
      "Adjust each portion in grams.",
      "Assign each food to breakfast, lunch, dinner or a snack.",
      "Read the protein, calorie and meal subtotal panels."
    ]
  },
  {
    file: "calorie-protein-calculator.html",
    slug: "calorie-protein-calculator",
    title: "Protein and Calorie Macro Split Calculator | UK",
    description:
      "Turn a daily calorie target and protein goal into grams of protein, carbohydrate and fat, with UK-friendly food context and live percentages.",
    ogTitle: "Protein and Calorie Macro Split Calculator",
    ogDescription:
      "Split a calorie target into protein, carbohydrate and fat, with live grams and percentages.",
    nav: "calculators",
    kind: "calculator",
    appKey: "calorie-protein-calculator",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "Macro split calculator" }
    ],
    about: ["Macronutrient splits", "Calorie targets", "Protein intake"],
    mentions: ["Carbohydrate", "Dietary fat", "Energy density"],
    keywords:
      "macro calculator UK, protein calorie calculator, macro split, protein carbs fat calculator",
    quickAnswer:
      "Protein and carbohydrate provide about 4 kcal per gram, and fat provides about 9 kcal per gram. Set protein first, then decide how the remaining calories are split between carbohydrate and fat. A higher protein share can help with fullness and muscle retention, but the best split is one you can follow consistently.",
    howTo: [
      "Enter your daily calorie target.",
      "Set a protein goal in grams or grams per kilogram.",
      "Choose a carbohydrate and fat balance.",
      "Check the live grams, calorie shares and protein per kilogram."
    ]
  },
  {
    file: "tdee-calculator.html",
    slug: "tdee-calculator",
    title: "TDEE Calculator UK: Maintenance, Deficit and Surplus",
    description:
      "Estimate BMR with Mifflin-St Jeor, calculate TDEE across activity levels, and pair maintenance, deficit or surplus calories with a daily protein target.",
    ogTitle: "UK TDEE and Calorie Deficit Calculator",
    ogDescription:
      "Estimate BMR and TDEE, then compare maintenance, deficit and surplus calorie targets.",
    nav: "calculators",
    kind: "calculator",
    appKey: "tdee-calculator",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "TDEE calculator" }
    ],
    about: ["Total Daily Energy Expenditure", "Basal metabolic rate", "Energy balance"],
    mentions: ["Mifflin-St Jeor equation", "Physical activity level", "Calorie deficit"],
    keywords:
      "TDEE calculator UK, calorie deficit calculator, BMR calculator, maintenance calories",
    quickAnswer:
      "TDEE is an estimate of the calories you burn in a day. It combines your resting energy needs with the energy used by movement, exercise and digestion. A common starting point is a 300 to 500 kcal daily deficit for fat loss, or a 200 to 300 kcal surplus for gradual weight gain. Treat the number as a starting estimate and adjust it using your own weight trend over two to four weeks.",
    howTo: [
      "Enter your age, sex, height and weight.",
      "Choose the activity level that matches your normal week.",
      "Pick a maintenance, deficit or surplus calorie target.",
      "Use the paired protein range and weekly weight trend to adjust."
    ]
  },
  {
    file: "bmi-calculator.html",
    slug: "bmi-calculator",
    title: "UK BMI Calculator: NHS Categories and Ethnic Thresholds",
    description:
      "Calculate BMI in kilograms or stones and pounds, with standard NHS adult categories and lower thresholds for South Asian, Chinese, Middle Eastern, Black African and African-Caribbean adults.",
    ogTitle: "UK BMI Calculator with Ethnic-Specific Thresholds",
    ogDescription:
      "BMI in UK units with standard NHS categories and lower thresholds for several ethnic groups.",
    nav: "calculators",
    kind: "calculator",
    appKey: "bmi-calculator",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "BMI calculator" }
    ],
    about: ["Body mass index", "Weight categories", "Ethnic-specific BMI thresholds"],
    mentions: ["NHS guidance", "NICE guidance", "Waist circumference"],
    keywords:
      "BMI calculator UK, NHS BMI, stones and pounds BMI, South Asian BMI thresholds",
    quickAnswer:
      "BMI is weight in kilograms divided by height in metres squared. For most UK adults, NHS categories are 18.5 to 24.9 for a healthy weight, 25 to 29.9 for overweight and 30 or above for obesity. For adults of South Asian, Chinese, Middle Eastern, Black African or African-Caribbean heritage, UK guidance uses lower thresholds: 23 for overweight and 27.5 for obesity.",
    howTo: [
      "Choose kilograms or stones and pounds.",
      "Enter your weight and height.",
      "Select the threshold set that applies to you.",
      "Read the BMI value, category and healthy weight range."
    ]
  },
  {
    file: "protein-scoop-calculator.html",
    slug: "protein-scoop-calculator",
    title: "Whey Scoop and Protein Cost Calculator | UK",
    description:
      "Convert a remaining protein gap into scoops of whey concentrate, whey isolate, clear whey or plant protein, with UK cost per serving and per 25 g of protein.",
    ogTitle: "Whey Scoop and Supplement Cost Calculator",
    ogDescription:
      "Turn a protein gap into scoops and compare cost per serving and per 25 g of protein.",
    nav: "calculators",
    kind: "calculator",
    appKey: "protein-scoop-calculator",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators", file: "calculators.html" },
      { name: "Scoop calculator" }
    ],
    about: ["Whey protein", "Plant protein", "Supplement cost"],
    mentions: ["Protein powder", "Cost per serving", "Protein per pound"],
    keywords:
      "whey scoop calculator, protein cost per serving, protein powder UK, plant protein cost",
    quickAnswer:
      "A typical whey scoop provides 20 to 25 g of protein and costs roughly 50p to £1.20 in the UK, depending on the product and pack size. Powder is a convenience food, not a requirement. Use it when you are short of your daily target, and compare the cost per 25 g of protein rather than the price of the tub alone.",
    howTo: [
      "Enter the protein still missing from your day.",
      "Choose whey concentrate, whey isolate, clear whey or plant protein.",
      "Adjust the product figures and pack price if you have a label.",
      "Read the number of scoops and the cost per serving."
    ]
  },
  {
    file: "disclaimer.html",
    slug: "disclaimer",
    title: "Disclaimer | proteincalculator.uk",
    description:
      "The medical and educational disclaimer for proteincalculator.uk. Our calculators provide general estimates for healthy UK adults, not medical advice.",
    ogTitle: "Disclaimer",
    ogDescription:
      "The medical and educational disclaimer for proteincalculator.uk.",
    nav: null,
    kind: "info",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Disclaimer" }
    ],
    about: ["Medical disclaimer", "Educational estimates"],
    mentions: ["General practice", "Registered dietitian", "Healthcare"],
    keywords: "proteincalculator.uk disclaimer, medical disclaimer, educational estimates"
  },
  {
    file: "privacy.html",
    slug: "privacy",
    title: "Privacy Notice | proteincalculator.uk",
    description:
      "How proteincalculator.uk handles your data. The calculators run in your browser, with no accounts, analytics, advertising or tracking cookies.",
    ogTitle: "Privacy Notice",
    ogDescription:
      "The calculators run in your browser, with no accounts, analytics or tracking cookies.",
    nav: null,
    kind: "info",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Privacy" }
    ],
    about: ["Privacy", "Browser-based calculations"],
    mentions: ["Cookies", "Analytics", "Local storage"],
    keywords: "proteincalculator.uk privacy, no cookies, browser calculator privacy"
  },
  {
    file: "calculators.html",
    slug: "calculators",
    title: "Nutrition Calculators for the UK | proteincalculator.uk",
    description:
      "All seven UK nutrition calculators in one place: daily protein, goal protein, food protein, macro split, TDEE, BMI and supplement cost.",
    ogTitle: "UK Nutrition Calculators",
    ogDescription:
      "Choose the protein, energy, BMI or supplement calculator that fits the question you are asking.",
    nav: "calculators",
    kind: "hub",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calculators" }
    ],
    about: ["Nutrition calculators", "Protein intake", "Energy needs", "Body mass index"],
    mentions: ["UK units", "Daily protein", "Calorie targets"],
    keywords:
      "UK nutrition calculators, protein calculator, BMI calculator, TDEE calculator, macro calculator",
    quickAnswer:
      "Start with the daily protein calculator if you want a target to work towards. Use the goal, food, macro, TDEE and scoop tools to plan meals, split energy and check supplement costs. The BMI calculator is a separate screening tool, not a measure of body composition.",
    faqs: [
      {
        q: "Which calculator should I use first?",
        a: "Use the daily protein calculator first. It gives a daily target based on your weight, activity and goal. The other tools help you turn that target into meals, energy and shopping decisions."
      },
      {
        q: "Do the calculators work in stones and pounds?",
        a: "The protein and BMI calculators accept kilograms or stones and pounds. The TDEE, macro and scoop calculators also show UK-friendly units and costs."
      },
      {
        q: "Do I need an account?",
        a: "No. There are no accounts, no cookies and no analytics. Every calculation runs in your browser, and nothing you type is sent to us."
      }
    ]
  },
  {
    file: "guides.html",
    slug: "guides",
    title: "UK Protein and Nutrition Guides | proteincalculator.uk",
    description:
      "Plain-English guides to protein, energy and healthy eating in the UK, with visible sources, update dates and no hype or quick fixes.",
    ogTitle: "UK Protein and Nutrition Guides",
    ogDescription:
      "Plain-English guides to protein, energy and healthy eating, with visible sources and update dates.",
    nav: "guides",
    kind: "guides",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Guides" }
    ],
    about: ["Protein", "Nutrition", "Healthy eating"],
    mentions: ["UK dietary guidance", "Energy balance", "Body mass index"],
    keywords:
      "UK nutrition guides, protein guide, healthy eating UK, protein per meal, BMI limitations",
    quickAnswer:
      "These guides explain the ideas behind the calculators in ordinary language. Each guide shows its sources and update date, and each one points back to the calculator that can put the idea into practice."
  },
  {
    file: "guides/uk-protein-recommendations.html",
    slug: "guides/uk-protein-recommendations",
    title: "UK Protein Guide: How Much You Need and Where to Get It",
    description:
      "A practical UK guide to protein: what the 0.75 g/kg RNI means, who may need more, realistic portions and how to spread protein across the day.",
    ogTitle: "Protein in the UK Diet",
    ogDescription:
      "What the UK RNI means, who may need more protein, and where to find it in everyday UK foods.",
    nav: "guides",
    kind: "article",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Guides", file: "guides.html" },
      { name: "Protein in the UK diet" }
    ],
    about: ["Protein", "UK dietary guidance", "Healthy eating"],
    mentions: ["Reference Nutrient Intake", "SACN", "Plant protein", "Whey protein"],
    keywords:
      "protein UK diet, how much protein, protein RNI, protein foods UK, plant protein",
    published: "2026-11-18",
    modified: "2026-12-19",
    section: "Protein",
    tags: ["Protein", "UK diet", "Healthy eating"],
    quickAnswer:
      "The UK RNI for protein is 0.75 g per kg per day, or about 56 g for a 75 kg adult. Many active adults choose 1.2 to 2.2 g/kg. You can meet either target with ordinary UK foods: eggs, milk, yoghurt, chicken, fish, beans, lentils, tofu and Quorn all contribute. Powder is optional.",
    faqs: [
      {
        q: "How much protein does the UK RNI recommend?",
        a: "The Reference Nutrient Intake for adults is 0.75 g of protein per kg of body weight per day. For a 75 kg adult that is about 56 g a day."
      },
      {
        q: "Is the RNI the same as an optimal intake?",
        a: "No. The RNI is set to meet the needs of nearly everyone in a healthy population and prevent deficiency. It is not a personal target for muscle gain, recovery or weight loss."
      },
      {
        q: "Can I get enough protein from plant foods?",
        a: "Yes, if you eat a varied diet with enough total energy. Beans, lentils, chickpeas, tofu, soya, nuts, seeds and wholegrains all provide protein. Combining different sources across the day is enough for most people."
      }
    ]
  },
  {
    file: "guides/bmi-limitations.html",
    slug: "guides/bmi-limitations",
    title: "What BMI Can and Cannot Tell You | UK Guide",
    description:
      "BMI is a quick screening tool, not a diagnosis. Here is what it measures, where the NHS and NICE thresholds come from, and what it misses.",
    ogTitle: "What BMI Can and Cannot Tell You",
    ogDescription:
      "A plain-English look at BMI, NHS categories and the things a single number cannot show.",
    nav: "guides",
    kind: "article",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Guides", file: "guides.html" },
      { name: "What BMI can and cannot tell you" }
    ],
    about: ["Body mass index", "Weight categories", "Health screening"],
    mentions: ["NHS", "NICE", "Waist circumference", "Body composition"],
    keywords:
      "BMI limitations, what BMI measures, NHS BMI categories, BMI ethnic thresholds",
    published: "2026-11-22",
    section: "Body metrics",
    tags: ["BMI", "Weight", "Health screening"],
    quickAnswer:
      "BMI compares your weight with your height. It is useful as a quick check across large groups, and it can prompt a helpful conversation with a clinician. It cannot tell you how much muscle or fat you carry, where fat is stored, or how fit you are. For that reason it should be read alongside other information, not on its own.",
    faqs: [
      {
        q: "Is BMI accurate for everyone?",
        a: "No. BMI can overstate risk in muscular adults and understate it in people with low muscle mass. UK guidance also uses lower thresholds for several ethnic groups because health risk can rise at a lower BMI."
      },
      {
        q: "What is a healthy BMI?",
        a: "For most UK adults, the NHS describes 18.5 to 24.9 as a healthy weight range. For adults of South Asian, Chinese, Middle Eastern, Black African or African-Caribbean heritage, UK guidance uses 23 as the overweight threshold and 27.5 as the obesity threshold."
      },
      {
        q: "Should I use BMI to decide my protein target?",
        a: "No. Protein needs are based on body weight, activity and goals. BMI is a separate screening measure. If your BMI is outside the healthy range, or you have a health condition, speak to a GP or registered dietitian before making big changes."
      }
    ]
  },
  {
    file: "guides/protein-per-meal.html",
    slug: "guides/protein-per-meal",
    title: "How to Spread Protein Across the Day | UK Meal Ideas",
    description:
      "How much protein to aim for at each meal, why the daily total matters most, and simple UK breakfast, lunch, dinner and snack ideas.",
    ogTitle: "How to Spread Protein Across the Day",
    ogDescription:
      "Per-meal protein targets and practical UK meal ideas for hitting your daily total.",
    nav: "guides",
    kind: "article",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Guides", file: "guides.html" },
      { name: "How to spread protein across the day" }
    ],
    about: ["Protein timing", "Meal planning", "Muscle protein synthesis"],
    mentions: ["Breakfast", "Lunch", "Dinner", "Greek yoghurt", "Eggs"],
    keywords:
      "protein per meal, protein timing, high protein breakfast UK, protein meal ideas",
    published: "2026-11-27",
    modified: "2026-12-19",
    section: "Meal planning",
    tags: ["Protein", "Meals", "Muscle"],
    quickAnswer:
      "Aim for 20 to 40 g of protein at each main meal, and repeat that across three or four meals. The total for the day still matters most. A simple UK pattern is eggs or yoghurt at breakfast, chicken, fish, beans or tofu at lunch, and a palm-sized protein portion at dinner.",
    faqs: [
      {
        q: "How much protein should I eat per meal?",
        a: "A practical range is 20 to 40 g per main meal for most adults. Larger or very active people may need more, and smaller people may need less. The daily total is the first thing to get right."
      },
      {
        q: "Does protein timing matter?",
        a: "It matters less than the daily total. Spreading protein across the day can make the target easier to reach and may support muscle maintenance, but you do not need to eat at a precise minute."
      },
      {
        q: "What is a high-protein breakfast in the UK?",
        a: "Two or three eggs on toast, Greek yoghurt with oats and seeds, or a bowl of porridge made with milk and topped with nuts are simple options. Each can provide roughly 20 g of protein."
      }
    ]
  },
  {
    file: "guides/protein-intake-chart-by-weight.html",
    slug: "guides/protein-intake-chart-by-weight",
    title: "Protein Intake Chart by Weight (kg and Stone) | UK",
    description:
      "Find your daily protein by body weight in kg or stone. See the UK reference intake and higher ranges for training, from 40 to 150 kg.",
    ogTitle: "Protein Intake Chart by Weight (kg and Stone) | UK",
    ogDescription:
      "Daily protein targets by body weight in kilograms and stones, with five g/kg ranges.",
    nav: "guides",
    kind: "article",
    noindex: false,
    schema: "part8",
    appName: "Protein intake by weight lookup",
    script: "calc-chart.js",
    hero: {
      src: "/img/ch1-og.jpg",
      alt: "Line chart of daily protein targets from 40 to 150 kg across five g/kg ranges",
      caption: "Protein intake by body weight: chart and daily targets"
    },
    diagrams: [
      {
        id: "ch2",
        src: "/img/ch2-heat-strip.svg",
        width: 900,
        height: 900,
        alt: "Full chart of daily protein grams from 40 to 150 kg across five g/kg ranges",
        caption: "The full chart: 40 to 150 kg in 5 kg steps across all five ranges. Values match the table and CSV."
      }
    ],
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Guides", file: "guides.html" },
      { name: "Protein intake chart by weight" }
    ],
    about: ["Protein", "Body weight", "Dietary reference value"],
    mentions: ["Stone (unit)", "Kilogram"],
    keywords:
      "protein intake by weight, protein intake chart by weight, recommended protein intake by weight, g of protein per kg, UK protein chart",
    published: "2026-12-19",
    modified: "2026-12-19",
    section: "Protein",
    tags: ["Protein", "UK diet", "Body weight"],
    quickAnswer:
      "This protein intake by weight chart shows daily grams for adults from 40 to 150 kg. Five ranges cover the UK RNI at 0.75 g/kg, an active level at 1.2 g/kg, a training level at 1.6 g/kg and upper levels at 2.0 and 2.2 g/kg. Pick the range that fits your week, then multiply it by your weight.",
    faqs: [
      {
        q: "How much protein should I eat by weight?",
        a: "Multiply your body weight in kilograms by the g/kg figure you choose. For example, 0.75 g/kg gives 60 g at 80 kg, and 1.6 g/kg gives 128 g."
      },
      {
        q: "What is the recommended protein intake by weight for adults?",
        a: "The UK RNI is 0.75 g per kg per day. Active adults often use 1.2 to 2.2 g/kg. The chart shows five ranges from 0.75 to 2.2 g/kg."
      },
      {
        q: "Why does the protein intake chart by weight stop at 150 kg?",
        a: "The chart covers 40 to 150 kg to keep the table useful for most adults. For a higher weight, multiply your weight in kilograms by the g/kg figure."
      },
      {
        q: "How many grams is 1 g, 2 g and 3 g protein per kg?",
        a: "At 1 g/kg, a 75 kg adult gets 75 g. At 2 g/kg it is 150 g, and at 3 g/kg it is 225 g."
      },
      {
        q: "How much protein if I weigh 100 kg?",
        a: "At 100 kg, 0.75 g/kg gives 75 g and 1.2 g/kg gives 120 g. Higher ranges give 160 g at 1.6 g/kg, 200 g at 2.0 g/kg and 220 g at 2.2 g/kg."
      },
      {
        q: "Does the chart apply to women and men?",
        a: "Yes. The g/kg approach works for both. The UK RNI is 56 g a day for men and 45 g for women."
      },
      {
        q: "Should I use body weight or lean body mass?",
        a: "The chart uses total body weight because it is simple to measure. People with a very high or very low body fat level may want advice from a dietitian."
      },
      {
        q: "What if I train with weights or want to lose fat?",
        a: "Training and a calorie deficit raise protein needs for many people. The 1.6 to 2.2 g/kg columns give a practical starting point, and a dietitian can tailor it."
      },
      {
        q: "How much protein for a 6 ft man?",
        a: "Height does not set protein needs. Body weight does. A 6 ft man who weighs 80 kg would use the 80 kg row, whatever his height."
      }
    ]
  },
  {
    file: "energy/tdee-activity-levels-explained.html",
    slug: "energy/tdee-activity-levels-explained",
    title: "TDEE Activity Levels Explained, with UK Job Examples",
    description:
      "Not sure which TDEE activity level to pick? See what sedentary, light, moderate and very active mean, with UK job examples.",
    ogTitle: "TDEE Activity Levels Explained, with UK Job Examples",
    ogDescription:
      "What the five TDEE activity multipliers mean and how to choose the right one.",
    nav: "guides",
    kind: "article",
    noindex: false,
    schema: "part8",
    appName: "TDEE activity level calculator",
    script: "calc-tdee-levels.js",
    hero: {
      src: "/img/ac1-og.jpg",
      alt: "Five-step staircase from a desk chair to a dumbbell showing TDEE activity levels",
      caption: "TDEE calculator activity level explained"
    },
    diagrams: [
      {
        id: "ac2",
        src: "/img/ac2-activity-ladder.svg",
        width: 900,
        height: 480,
        alt: "Five activity levels with multipliers and calories for a 75 kg man",
        caption: "The five activity multipliers and example TDEE values for a 75 kg man with a BMR of 1,673.75 kcal."
      }
    ],
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "TDEE calculator", file: "tdee-calculator.html" },
      { name: "Activity levels" }
    ],
    about: ["Total Daily Energy Expenditure", "Basal metabolic rate", "Physical activity level"],
    mentions: ["Non-exercise activity thermogenesis", "Mifflin-St Jeor equation"],
    keywords:
      "tdee calculator activity level explained, tdee activity level multiplier, what activity level am i, tdee moderate activity",
    published: "2026-12-19",
    modified: "2026-12-19",
    section: "Energy",
    tags: ["Energy", "Calories", "Activity"],
    quickAnswer:
      "Most TDEE calculators use five activity multipliers: 1.2 for sedentary, 1.375 for light, 1.55 for moderate, 1.725 for very active and 1.9 for extra active. Pick the level that matches a typical week. For a 35-year-old man at 75 kg and 175 cm, BMR is about 1,674 kcal and moderate TDEE is about 2,594 kcal.",
    faqs: [
      {
        q: "What are the five TDEE activity multipliers?",
        a: "The multipliers run from 1.2 for sedentary to 1.9 for extra active. Light uses 1.375, moderate 1.55 and very active 1.725. The calculator multiplies BMR by one of these numbers."
      },
      {
        q: "How do I know which activity level to pick?",
        a: "Match the level to a typical week, including work, walking, chores and training. If you sit between two levels, start with the lower one and adjust after two or three weeks."
      },
      {
        q: "What counts as light exercise?",
        a: "Light activity usually means one to three exercise sessions a week. It can include brisk walks, gentle cycling, yoga or light strength training, alongside ordinary daily movement."
      },
      {
        q: "Is a desk job with gym three times a week moderate?",
        a: "It can be. A desk job with strength training three times a week often fits the moderate level, especially if you also walk or cycle regularly."
      },
      {
        q: "Should I add exercise calories to TDEE?",
        a: "No, not when the multiplier already includes your training. Choose one method and stay consistent. Adding workouts again can overstate your daily energy needs."
      },
      {
        q: "What if I work from home and rarely leave the house?",
        a: "A working from home routine with little walking often fits the sedentary level. Add a daily walk or short workouts and your average week may move up one level."
      },
      {
        q: "What counts as very active?",
        a: "A very active level applies to people who train six or seven days a week. It also suits some people with physically demanding jobs, though individual estimates still vary."
      },
      {
        q: "Can I average my activity over a week?",
        a: "Yes. Multiply each day's TDEE by its frequency, add the results and divide by seven. A weekly average handles rest days and busy days well."
      },
      {
        q: "How accurate is a physical activity level calculator?",
        a: "It gives a planning estimate, not a measurement. Real energy needs vary with body composition, movement and routine. Track weight and energy for a few weeks and adjust."
      }
    ]
  },
  {
    file: "energy/calories-in-protein-grams.html",
    slug: "energy/calories-in-protein-grams",
    title: "How Many Calories in 30 g of Protein? (Quick Answer)",
    description:
      "30 g of protein is 120 calories (4 kcal per gram). See tables for 10 to 100 g, protein powder, and why real foods have more.",
    ogTitle: "How Many Calories in 30 g of Protein? (Quick Answer)",
    ogDescription:
      "Protein provides 4 kcal per gram. See calories and kilojoules for common gram amounts.",
    nav: "guides",
    kind: "article",
    noindex: false,
    schema: "part8",
    appName: "Protein calories calculator",
    script: "calc-protein-kcal.js",
    hero: {
      src: "/img/ca1-og.jpg",
      alt: "Balance scale with a gram weight and a flame icon showing calories in protein",
      caption: "How many calories is 30g of protein?"
    },
    diagrams: [
      {
        id: "ca2",
        src: "/img/ca2-protein-calories.svg",
        width: 900,
        height: 480,
        alt: "Calories in 5 to 100 grams of protein at 4 kilocalories per gram",
        caption: "Calories in protein from 5 g to 100 g at 4 kcal per gram, with 30 g highlighted at 120 kcal."
      }
    ],
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Calorie and protein calculator", file: "calorie-protein-calculator.html" },
      { name: "Calories in protein" }
    ],
    about: ["Protein", "Kilocalorie"],
    mentions: ["Kilojoule", "Whey protein"],
    keywords:
      "how many calories is 30g of protein, calories in protein, 4 kcal per gram, protein powder calories",
    published: "2026-12-19",
    modified: "2026-12-19",
    section: "Energy",
    tags: ["Energy", "Protein", "Calories"],
    quickAnswer:
      "Protein provides about 4 kcal per gram, or 17 kJ per gram. So 30 g of pure protein gives about 120 kcal and 510 kJ. If you are weighing protein powder, read the label: 30 g of powder usually contains less protein and may include carbohydrate and fat.",
    faqs: [
      {
        q: "How many calories are in 1 gram of protein?",
        a: "Protein provides about 4 kcal per gram, or 17 kJ per gram. Multiply any protein gram amount by these figures to estimate its energy."
      },
      {
        q: "How many calories is 30g of protein?",
        a: "30 g of protein gives about 120 kcal, or 510 kJ. Multiply 30 by 4 for kcal and by 17 for kJ."
      },
      {
        q: "Is 30 g of protein powder the same as 30 g of protein?",
        a: "No. Powder weight includes protein, carbohydrate, fat and other ingredients. Check the label for protein per serving and total calories."
      },
      {
        q: "How many calories is 20 grams of protein?",
        a: "20 g of protein gives about 80 kcal. It also provides about 340 kJ."
      },
      {
        q: "How many calories in 10g protein?",
        a: "10 g of protein gives about 40 kcal, or 170 kJ."
      },
      {
        q: "How many calories is 50g of protein?",
        a: "50 g of protein gives about 200 kcal, or 850 kJ."
      },
      {
        q: "Do protein calories count towards my daily total?",
        a: "Yes. Protein supplies 4 kcal per gram, so it counts toward your daily calorie intake like carbohydrate and fat. Use the calorie and protein calculator to see the split."
      },
      {
        q: "How do I convert protein grams on a label into calories?",
        a: "Multiply the protein grams by 4 to estimate kcal, or by 17 to estimate kJ. The label may already show total calories per serving."
      },
      {
        q: "Why do kcal and kJ give different numbers?",
        a: "They are two units for the same energy. The British Nutrition Foundation lists protein as 4 kcal and 17 kJ per gram."
      }
    ]
  },
  {
    file: "protein-powder/measure-protein-powder-without-a-scoop.html",
    slug: "protein-powder/measure-protein-powder-without-a-scoop",
    title: "How to Measure Protein Powder Without a Scoop",
    description:
      "No scoop? Weigh your protein powder on kitchen scales. See why a tablespoon is a poor guide and how to find your serving.",
    ogTitle: "How to Measure Protein Powder Without a Scoop",
    ogDescription:
      "Calibrate a kitchen spoon with scales, then use your own grams per spoon.",
    nav: "guides",
    kind: "article",
    noindex: false,
    schema: "part8",
    appName: "Spoon calculator for your own powder",
    script: "calc-measure.js",
    hero: {
      src: "/img/me1-og.jpg",
      alt: "Kitchen scale, bowl, level spoon and shaker for measuring protein powder",
      caption: "How to measure protein powder without a scoop"
    },
    diagrams: [
      {
        id: "me2",
        src: "/img/me2-spoon-compare.svg",
        width: 900,
        height: 360,
        alt: "A level spoon and a heaped spoon of protein powder next to scales",
        caption: "Level and heaped spoons differ. Check your own spoon on scales."
      }
    ],
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Protein scoop calculator", file: "protein-scoop-calculator.html" },
      { name: "Measure without a scoop" }
    ],
    about: ["Protein powder", "Kitchen scales"],
    mentions: ["Tablespoon", "Whey protein"],
    keywords:
      "how to measure protein powder without a scoop, protein powder tablespoon, protein powder grams, protein serving size",
    published: "2026-12-19",
    modified: "2026-12-19",
    section: "Supplements",
    tags: ["Supplements", "Protein", "Measurement"],
    quickAnswer:
      "To measure protein powder without a scoop, use a kitchen scale first. Put a clean container on the scale, tare it, then add powder until you reach the serving size on the label. If you have no scale, calibrate a dry spoon by weighing it once and noting the grams it holds.",
    faqs: [
      {
        q: "Can I use a tablespoon instead of a protein powder scoop?",
        a: "Yes, if you know how many grams your tablespoon holds for that powder. Weigh a level spoonful once, then use that figure to measure servings."
      },
      {
        q: "How many tablespoons in a scoop of protein powder?",
        a: "There is no fixed number, because scoop capacity and powder density vary by brand. Check the label serving in grams."
      },
      {
        q: "How do I measure 30g protein powder?",
        a: "Weigh 30 g of powder on kitchen scales, or divide 30 by the grams in one level spoon."
      },
      {
        q: "How many cups is a scoop of protein powder?",
        a: "It varies by scoop and powder. Cup sizes also vary, so weighing gives a more reliable result than a cup."
      },
      {
        q: "Can I measure protein powder with a regular kitchen spoon?",
        a: "Yes, as a rough guide. Level the spoon and check its weight on scales once."
      },
      {
        q: "How do I measure protein powder without any scales?",
        a: "Use a level spoon and accept some variation. Without scales you cannot know exact grams, so keep the measure consistent."
      },
      {
        q: "Do different whey powders need different measures?",
        a: "Yes. Whey concentrate, isolate and blends can differ in density. Check each new tub with a level spoon."
      },
      {
        q: "How do I calibrate a spoon with kitchen scales?",
        a: "Zero the scales with the empty spoon on them. Fill and level the spoon, weigh it, and repeat for an average."
      },
      {
        q: "Are protein powders food supplements?",
        a: "In the UK, food supplements count as food, not medicines. Check the label for serving, protein and warnings."
      }
    ]
  },
  {
    file: "about.html",
    slug: "about",
    title: "About proteincalculator.uk | Our Approach",
    description:
      "Who runs proteincalculator.uk, how the calculators are built, and the editorial rules we use for sources, dates and health claims.",
    ogTitle: "About proteincalculator.uk",
    ogDescription:
      "How we build plain UK nutrition calculators, choose sources and keep the site free of tracking.",
    nav: "about",
    kind: "about",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "About" }
    ],
    about: ["Nutrition education", "Editorial standards", "Health information"],
    mentions: ["SACN", "NHS", "NICE", "British Nutrition Foundation"],
    keywords:
      "about proteincalculator.uk, nutrition calculator editorial policy, UK health information"
  },
  {
    file: "contact.html",
    slug: "contact",
    title: "Contact proteincalculator.uk",
    description:
      "Contact the proteincalculator.uk editorial team about corrections, sources, accessibility or general questions. Email hello@proteincalculator.uk.",
    ogTitle: "Contact proteincalculator.uk",
    ogDescription:
      "Send a correction, source suggestion or accessibility note to hello@proteincalculator.uk.",
    nav: "contact",
    kind: "contact",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Contact" }
    ],
    about: ["Contact information", "Corrections", "Accessibility"],
    mentions: ["Email", "Editorial team"],
    keywords: "contact proteincalculator.uk, nutrition calculator corrections, accessibility"
  },
  {
    file: "glossary.html",
    slug: "glossary",
    title: "Nutrition Glossary: Plain-English Definitions | UK",
    description:
      "Plain-English definitions of protein, energy and UK nutrition terms, from RNI and TDEE to muscle protein synthesis and whey isolate.",
    ogTitle: "Nutrition Glossary",
    ogDescription:
      "Plain-English definitions of the protein, energy and UK nutrition terms used on this site.",
    nav: "glossary",
    kind: "glossary",
    modified: "2026-12-19",
    breadcrumb: [
      { name: "Home", file: "index.html" },
      { name: "Glossary" }
    ],
    about: ["Nutrition terms", "Protein", "Energy metabolism"],
    mentions: ["Reference Nutrient Intake", "Total Daily Energy Expenditure", "Body mass index"],
    keywords:
      "nutrition glossary UK, protein terms, TDEE meaning, RNI meaning, macro definition",
    quickAnswer:
      "This glossary explains the words used across the site in everyday language. Each entry is short, linked to the page where the idea appears, and checked against UK guidance where a definition has a formal meaning."
  }
];

const pageSchema = JSON.parse(
  readFileSync(resolve("src/pages/page-schema.json"), "utf8")
);

function normaliseSchema(value) {
  let text = JSON.stringify(value);
  text = text.replaceAll(
    "https://proteincalculator.uk/index.html#",
    "https://proteincalculator.uk/#"
  );
  text = text.replaceAll(
    "https://proteincalculator.uk/index.html",
    "https://proteincalculator.uk/"
  );
  text = text.replace(
    /https:\/\/proteincalculator\.uk\/([a-z0-9/-]+)\.html#/g,
    "https://proteincalculator.uk/$1#"
  );
  text = text.replace(
    /https:\/\/proteincalculator\.uk\/([a-z0-9/-]+)\.html/g,
    "https://proteincalculator.uk/$1"
  );
  return JSON.parse(text);
}

function pageUrl(page) {
  if (page.file === "index.html") return `${SITE}/`;
  return `${SITE}/${page.file.replace(/\.html$/, "")}`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function cleanCopy(text) {
  let out = text;
  out = out.replace(
    /<option([^>]*)>([^<]*)—([^<]*)<\/option>/g,
    (_, attrs, before, after) =>
      `<option${attrs}>${before.trim()} (${after.trim()})</option>`
  );
  out = out.replace(
    /What the UK RNI means — and what it does not/g,
    "What the UK RNI means, and what it does not"
  );
  out = out.replace(
    /Educational estimates only — not medical advice\./g,
    "Educational estimates only, not medical advice."
  );
  out = out.replace(
    /Protein sources only — this is not a complete diet\./g,
    "Protein sources only, so this is not a complete diet."
  );
  out = out.replace(/>—</g, ">-<");
  out = out.replace(/>([^<>]+) — ([^<>]+)</g, ">$1: $2<");
  out = out.replace(/\s*—\s*/g, ", ");
  out = out.replace(/evidence-informed/g, "research-based");
  out = out.replace(/Evidence-informed/g, "Research-based");
  out = out.replace(/comprehensive/gi, "complete");
  out = out.replace(/\bleverage\b/gi, "use");
  out = out.replace(/\bseamless\b/gi, "simple");
  out = out.replace(/\brobust\b/gi, "reliable");
  out = out.replace(/\bholistic\b/gi, "whole-person");
  out = out.replace(/\bempower\b/gi, "help");
  out = out.replace(/\bunlock\b/gi, "open up");
  out = out.replace(/\bdelve\b/gi, "look");
  out = out.replace(/\bfurthermore\b/gi, "also");
  out = out.replace(/\bmyriad\b/gi, "many");
  out = out.replace(/\bin today's\b/gi, "in the current");
  out = out.replace(/\blook no further\b/gi, "this is a good place to start");
  out = out.replace(/\bYogurt\b/g, "Yoghurt");
  out = out.replace(/\byogurt\b/g, "yoghurt");
  out = out.replace(/Last reviewed/g, "Last updated");
  out = out.replace(/Review dates/g, "Update dates");
  out = out.replace(/review dates/g, "update dates");
  out = out.replace(/a review date/g, "an update date");
  out = out.replace(/review date/g, "update date");
  out = out.replace(/2026-12-03/g, MODIFIED);
  out = out.replace(/3 December 2026/g, UPDATED_LABEL);
  return out;
}

const ROOT_ASSETS = new Set([
  "output.css",
  "favicon.ico",
  "favicon.svg",
  "apple-touch-icon.png",
  "site.webmanifest",
  "og-image.png",
  "icon-16.png",
  "icon-32.png",
  "icon-48.png",
  "icon-192.png",
  "icon-512.png",
  "icon-maskable-512.png",
  "robots.txt",
  "sitemap.xml",
  "llms.txt"
]);

const DATA_ASSETS = new Set(["data/protein-by-weight-uk.csv"]);

function siteFileExists(sitePath) {
  if (ROOT_ASSETS.has(sitePath) || DATA_ASSETS.has(sitePath) || sitePath.startsWith("js/") || sitePath.startsWith("img/")) return true;
  return pages.some((page) => page.file === sitePath);
}

// Pages are built with clean, extensionless URLs: internal page links must not
// expose .html, matching the canonical, Open Graph and sitemap URLs. Assets keep
// their extensions. Paths are resolved against the site root, then rebased
// relative to the current page so the preview server serves them.
function relativizeLinks(html, file) {
  const dir = posix.dirname(file);
  const rebased = html.replace(/\b(href|src|action)="([^"]*)"/g, (match, attr, value) => {
    if (!value) return match;
    if (/^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(value)) return match;
    const splitAt = value.search(/[?#]/);
    const path = splitAt === -1 ? value : value.slice(0, splitAt);
    const suffix = splitAt === -1 ? "" : value.slice(splitAt);
    if (!path) return match;
    let sitePath = path.startsWith("/") ? path.slice(1) : path;
    if (sitePath === "") sitePath = "index.html";
    const hasExtension = /\.[a-z0-9]+$/i.test(sitePath);
    const pagePath = hasExtension ? sitePath : `${sitePath}.html`;
    if (!siteFileExists(pagePath)) return match;

    if (pagePath.endsWith(".html")) {
      const relative = posix.relative(dir, pagePath) || pagePath;
      if (pagePath === "index.html") {
        const parent = posix.dirname(relative);
        return `${attr}="${parent === "." ? "./" : `${parent}/`}${suffix}"`;
      }
      return `${attr}="${relative.slice(0, -5)}${suffix}"`;
    }

    const relative = posix.relative(dir, sitePath) || sitePath;
    return `${attr}="${relative}${suffix}"`;
  });
  return rebased.replace(/\bsrcset="([^"]*)"/g, (match, value) => {
    const parts = value.split(",").map((part) => {
      const trimmed = part.trim();
      if (!trimmed) return trimmed;
      const [url, ...descriptor] = trimmed.split(/\s+/);
      if (!url || /^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(url)) return trimmed;
      const sitePath = url.startsWith("/") ? url.slice(1) : url;
      if (!siteFileExists(sitePath)) return trimmed;
      const relative = posix.relative(dir, sitePath) || sitePath;
      return [relative, ...descriptor].join(" ");
    });
    return `srcset="${parts.join(", ")}"`;
  });
}

const navigationItems = [
  { href: "guides.html", label: "Guides", key: "guides" },
  { href: "about.html", label: "About", key: "about" },
  { href: "contact.html", label: "Contact", key: "contact" }
];

function logoMarkup(extraClass = "") {
  return `<a class="inline-flex min-h-11 items-center gap-2.5 ${extraClass}" href="index.html" aria-label="${BRAND} home">
              <img class="h-9 w-auto shrink-0" src="/img/brand/logo-wordmark.svg" width="420" height="64" alt="${BRAND}">
            </a>`;
}

function renderHeader(page) {
  const calculatorLinks = calculators
    .map(
      (item) => `<a class="nav-dropdown-link" href="${item.file}">
                <span class="nav-dropdown-title">${item.short}</span>
                <span class="nav-dropdown-description">${item.desc}</span>
              </a>`
    )
    .join("\n              ");

  const desktopNav = `<nav aria-label="Primary" class="hidden items-center gap-0.5 lg:flex">
          <details class="nav-dropdown">
            <summary class="nav-dropdown-trigger no-marker">
              Calculators
              <svg class="h-3.5 w-3.5" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M5.2 7.2a1 1 0 0 1 1.4 0L10 10.6l3.4-3.4a1 1 0 1 1 1.4 1.4l-4.1 4.1a1 1 0 0 1-1.4 0L5.2 8.6a1 1 0 0 1 0-1.4Z" clip-rule="evenodd"/></svg>
            </summary>
            <div id="calculators-menu" class="nav-dropdown-panel">
              <div class="grid gap-1 sm:grid-cols-2">
                ${calculatorLinks}
              </div>
              <a class="nav-dropdown-footer" href="calculators.html">
                <span>See all calculators</span>
                <span aria-hidden="true">→</span>
              </a>
            </div>
          </details>
          ${navigationItems
            .map(
              (item) =>
                `<a class="nav-link" href="${item.href}"${
                  page.nav === item.key ? ' aria-current="page"' : ""
                }>${item.label}</a>`
            )
            .join("\n          ")}
        </nav>`;

  const mobileGroups = `<div class="px-1 py-1">
            <p class="px-3 pb-1 pt-2 text-xs font-semibold uppercase tracking-wider text-muted">Calculators</p>
            <ul class="grid gap-0.5">
              ${calculators
                .map(
                  (item) =>
                    `<li><a class="nav-link w-full" href="${item.file}">${item.name}</a></li>`
                )
                .join("\n              ")}
              <li><a class="nav-link w-full" href="calculators.html">All calculators</a></li>
            </ul>
            <p class="px-3 pb-1 pt-3 text-xs font-semibold uppercase tracking-wider text-muted">Learn</p>
            <ul class="grid gap-0.5">
              <li><a class="nav-link w-full" href="guides.html"${page.nav === "guides" ? ' aria-current="page"' : ""}>Guides</a></li>
              <li><a class="nav-link w-full" href="glossary.html"${page.nav === "glossary" ? ' aria-current="page"' : ""}>Glossary</a></li>
              <li><a class="nav-link w-full" href="about.html"${page.nav === "about" ? ' aria-current="page"' : ""}>About</a></li>
              <li><a class="nav-link w-full" href="contact.html"${page.nav === "contact" ? ' aria-current="page"' : ""}>Contact</a></li>
            </ul>
          </div>`;

  return `<header class="site-header">
    <div class="container-page flex min-h-16 items-center justify-between gap-3">
      ${logoMarkup()}

      ${desktopNav}

      <details class="relative lg:hidden">
        <summary class="btn btn-secondary no-marker">Menu</summary>
        <nav aria-label="Mobile" class="absolute right-0 top-12 z-50 max-h-[calc(100vh-5rem)] w-72 overflow-y-auto rounded-xl border border-line bg-white p-2 shadow-xl">
          ${mobileGroups}
          <div class="mt-1 border-t border-line px-1 pb-1 pt-2">
            <a class="nav-link w-full" href="disclaimer.html">Disclaimer</a>
            <a class="nav-link w-full" href="privacy.html">Privacy</a>
          </div>
        </nav>
      </details>
    </div>
  </header>`;
}

function renderFooter() {
  return `<footer class="mt-16 border-t border-line bg-white">
    <div class="container-page py-10">
      <div class="grid gap-8 md:grid-cols-12">
        <div class="md:col-span-4">
          ${logoMarkup()}
          <p class="mt-3 max-w-sm text-sm leading-relaxed text-muted">Free UK nutrition calculators for protein, energy, body metrics and supplements. Written for healthy adults, with sources shown and no medical claims.</p>
          <p class="mt-3 text-xs leading-relaxed text-muted">No accounts. No cookies. No analytics. Calculations run in your browser.</p>
        </div>
        <nav class="md:col-span-3" aria-label="Calculators">
          <p class="text-xs font-semibold uppercase tracking-wider text-muted">Calculators</p>
          <ul class="mt-3 grid gap-2 text-sm">
            ${calculators
              .map(
                (item) =>
                  `<li><a class="hover:text-primary" href="${item.file}">${item.short}</a></li>`
              )
              .join("\n            ")}
            <li><a class="font-semibold text-primary hover:text-primary-strong" href="calculators.html">All calculators</a></li>
          </ul>
        </nav>
        <nav class="md:col-span-2" aria-label="Learn">
          <p class="text-xs font-semibold uppercase tracking-wider text-muted">Learn</p>
          <ul class="mt-3 grid gap-2 text-sm">
            <li><a class="hover:text-primary" href="guides.html">Guides</a></li>
            <li><a class="hover:text-primary" href="glossary.html">Glossary</a></li>
            <li><a class="hover:text-primary" href="index.html#methodology">Methodology</a></li>
            <li><a class="hover:text-primary" href="index.html#sources">Sources</a></li>
          </ul>
        </nav>
        <nav class="md:col-span-3" aria-label="Site information">
          <p class="text-xs font-semibold uppercase tracking-wider text-muted">Site</p>
          <ul class="mt-3 grid gap-2 text-sm">
            <li><a class="hover:text-primary" href="about.html">About</a></li>
            <li><a class="hover:text-primary" href="contact.html">Contact</a></li>
            <li><a class="hover:text-primary" href="disclaimer.html">Disclaimer</a></li>
            <li><a class="hover:text-primary" href="privacy.html">Privacy</a></li>
          </ul>
        </nav>
      </div>
      <div class="mt-8 flex flex-col gap-2 border-t border-line pt-6 text-xs text-muted sm:flex-row sm:items-center sm:justify-between">
        <p>&copy; 2026 ${BRAND}</p>
        <p>Educational estimates only, not medical advice.</p>
      </div>
    </div>
  </footer>`;
}

function breadcrumbMarkup(items) {
  if (items.length < 2) return "";
  const parts = items
    .map((item, index) => {
      const last = index === items.length - 1;
      const content =
        item.file && !last
          ? `<a class="prose-link" href="${item.file}">${escapeHtml(item.name)}</a>`
          : `<span${last ? ' aria-current="page"' : ""}>${escapeHtml(item.name)}</span>`;
      return `<li>${content}</li>`;
    })
    .join('\n          <li aria-hidden="true">/</li>\n          ');
  return `<nav aria-label="Breadcrumb" class="pt-6">
        <ol class="flex flex-wrap items-center gap-2 text-xs text-muted">
          ${parts}
        </ol>
      </nav>`;
}

function quickAnswerMarkup(page) {
  if (!page.quickAnswer) return "";
  const modified = page.modified || MODIFIED;
  const modifiedLabel = page.modified ? formatDateLabel(page.modified) : UPDATED_LABEL;
  return `<section class="pb-8" aria-labelledby="quick-answer-heading">
        <div class="quick-answer">
          <p class="quick-answer-label" id="quick-answer-heading">Quick answer</p>
          <p class="quick-answer-text">${escapeHtml(page.quickAnswer)}</p>
          <p class="mt-3 text-xs text-muted">Last updated <time datetime="${modified}">${modifiedLabel}</time>. Educational estimate, not medical advice.</p>
        </div>
      </section>`;
}

function faqMarkup(faqs) {
  const items = faqs
    .map(
      (item) => `<details class="faq">
            <summary>${escapeHtml(item.q)}<span class="faq-icon" aria-hidden="true">+</span></summary>
            <p class="pb-4 pr-8 text-sm leading-relaxed text-muted">${escapeHtml(item.a)}</p>
          </details>`
    )
    .join("\n          ");
  return `<section aria-labelledby="faq-heading" class="border-t border-line py-12">
        <h2 id="faq-heading" class="text-2xl font-semibold tracking-tight sm:text-3xl">Frequently asked questions</h2>
        <div class="mt-6 divide-y divide-line border-y border-line">
          ${items}
        </div>
      </section>`;
}

function breadcrumbSchema(page) {
  return {
    "@type": "BreadcrumbList",
    "@id": `${pageUrl(page)}#breadcrumb`,
    itemListElement: page.breadcrumb.map((item, index) => ({
      "@type": "ListItem",
      position: index + 1,
      name: item.name,
      item: item.file
        ? item.file === "index.html"
          ? `${SITE}/`
          : `${SITE}/${item.file.replace(/\.html$/, "")}`
        : pageUrl(page)
    }))
  };
}

function buildGraph(page) {
  const url = pageUrl(page);
  const organization = {
    "@type": "Organization",
    "@id": `${SITE}/#organization`,
    name: BRAND,
    alternateName: "Protein Calculator UK",
    url: `${SITE}/`,
    logo: {
      "@type": "ImageObject",
      url: `${SITE}/img/brand/logo.svg`,
      width: 48,
      height: 48,
      encodingFormat: "image/svg+xml"
    },
    image: OG_IMAGE,
    email: EMAIL,
    description:
      "A small UK nutrition publisher building plain-English calculators and guides for protein, energy and healthy eating.",
    foundingDate: "2026",
    areaServed: { "@type": "Country", name: "United Kingdom" },
    knowsAbout: knowledge
  };

  const website = {
    "@type": "WebSite",
    "@id": `${SITE}/#website`,
    url: `${SITE}/`,
    name: BRAND,
    description:
      "Free UK nutrition calculators for protein, BMI, calories and supplements, with sources and review dates.",
    publisher: { "@id": `${SITE}/#organization` },
    inLanguage: "en-GB"
  };

  const isArticle = page.kind === "article";
  const webpage = {
    "@type": isArticle
      ? ["WebPage", "ItemPage"]
      : page.kind === "about"
        ? "AboutPage"
        : page.kind === "contact"
          ? "ContactPage"
          : "WebPage",
    "@id": `${url}#webpage`,
    url,
    name: page.title,
    description: page.description,
    isPartOf: { "@id": `${SITE}/#website` },
    inLanguage: "en-GB",
    datePublished: page.published || PUBLISHED,
    dateModified: page.modified || MODIFIED,
    author: { "@id": `${SITE}/#organization` },
    publisher: { "@id": `${SITE}/#organization` },
    primaryImageOfPage: { "@id": `${url}#primaryimage` },
    breadcrumb: { "@id": `${url}#breadcrumb` },
    about: page.about.map((name) => ({ "@type": "Thing", name })),
    mentions: page.mentions.map((name) => ({ "@type": "Thing", name })),
    keywords: page.keywords,
    audience: {
      "@type": "PeopleAudience",
      geographicArea: { "@type": "Country", name: "United Kingdom" },
      suggestedMinAge: 18
    }
  };

  if (page.kind === "calculator" || page.kind === "article" || page.kind === "hub") {
    webpage.speakable = {
      "@type": "SpeakableSpecification",
      cssSelector: [".quick-answer", "h1"]
    };
  }

  if (page.kind === "about") {
    webpage.mainEntity = { "@id": `${SITE}/#organization` };
  }

  if (page.kind === "calculator") {
    webpage.mainEntity = { "@id": `${url}#app` };
  }

  const primaryImageUrl = page.hero ? `${SITE}${page.hero.src}` : OG_IMAGE;
  const image = {
    "@type": "ImageObject",
    "@id": `${url}#primaryimage`,
    url: primaryImageUrl,
    width: 1200,
    height: 630,
    caption: page.hero ? page.hero.caption : `${page.ogTitle} | ${BRAND}`
  };

  const diagramNodes = (page.diagrams || []).map((diagram) => ({
    "@type": "ImageObject",
    "@id": `${url}#diagram-${diagram.id}`,
    url: `${SITE}${diagram.src}`,
    width: diagram.width,
    height: diagram.height,
    caption: diagram.caption
  }));

  const graph = [organization, website, webpage, image, ...diagramNodes, breadcrumbSchema(page)];

  if (page.appKey && pageSchema[page.appKey]) {
    graph.push(...normaliseSchema(pageSchema[page.appKey]));
  }

  if (page.faqs) {
    graph.push({
      "@type": "FAQPage",
      "@id": `${url}#faq`,
      mainEntity: page.faqs.map((item) => ({
        "@type": "Question",
        name: item.q,
        acceptedAnswer: { "@type": "Answer", text: item.a }
      }))
    });
  }

  if (page.kind === "hub") {
    graph.push({
      "@type": "ItemList",
      "@id": `${url}#calculator-list`,
      name: "UK nutrition calculators",
      numberOfItems: calculators.length,
      itemListElement: calculators.map((item, index) => ({
        "@type": "ListItem",
        position: index + 1,
        name: item.name,
        url: pageUrl(item)
      }))
    });
  }

  if (page.kind === "guides") {
    const posts = pages.filter((item) => item.kind === "article" && !item.noindex);
    graph.push({
      "@type": "CollectionPage",
      "@id": `${url}#collection`,
      name: "UK protein and nutrition guides",
      description: page.description,
      inLanguage: "en-GB",
      isPartOf: { "@id": `${SITE}/#website` },
      hasPart: posts.map((item) => ({ "@id": `${pageUrl(item)}#article` }))
    });
    graph.push({
      "@type": "ItemList",
      "@id": `${url}#article-list`,
      name: "UK nutrition guides",
      numberOfItems: posts.length,
      itemListElement: posts.map((item, index) => ({
        "@type": "ListItem",
        position: index + 1,
        name: item.title,
        url: pageUrl(item)
      }))
    });
  }

  if (page.kind === "article") {
    const words = page.wordCount || 0;
    graph.push({
      "@type": "Article",
      "@id": `${url}#article`,
      headline: page.title,
      description: page.description,
      url,
      mainEntityOfPage: { "@id": `${url}#webpage` },
      image: (page.diagrams || []).length
        ? [
            { "@id": `${url}#primaryimage` },
            ...page.diagrams.map((diagram) => ({ "@id": `${url}#diagram-${diagram.id}` }))
          ]
        : { "@id": `${url}#primaryimage` },
      datePublished: page.published,
      dateModified: page.modified || MODIFIED,
      author: { "@id": `${SITE}/#organization` },
      publisher: { "@id": `${SITE}/#organization` },
      inLanguage: "en-GB",
      articleSection: page.section,
      keywords: page.tags.join(", "),
      wordCount: words,
      isPartOf: { "@id": `${SITE}/#website` },
      about: page.about.map((name) => ({ "@type": "Thing", name })),
      mentions: page.mentions.map((name) => ({ "@type": "Thing", name }))
    });
  }

  if (page.kind === "contact") {
    graph.push({
      "@type": "ContactPoint",
      "@id": `${url}#contactpoint`,
      contactType: "Editorial enquiries",
      email: EMAIL,
      availableLanguage: "English",
      areaServed: { "@type": "Country", name: "United Kingdom" },
      url
    });
  }

  if (page.kind === "glossary") {
    graph.push({
      "@type": "DefinedTermSet",
      "@id": `${url}#glossary`,
      name: "UK nutrition glossary",
      description: page.description,
      inLanguage: "en-GB",
      hasDefinedTerm: glossaryTerms.map((term) => ({
        "@type": "DefinedTerm",
        "@id": `${url}#${term.id}`,
        name: term.term,
        description: term.definition,
        inDefinedTermSet: { "@id": `${url}#glossary` }
      }))
    });
  }

  return {
    "@context": "https://schema.org",
    "@graph": graph
  };
}

const glossaryTerms = [
  {
    id: "rni",
    term: "Reference Nutrient Intake (RNI)",
    definition:
      "The amount of a nutrient that meets the needs of about 97.5% of a healthy population group. The UK protein RNI for adults is 0.75 g per kg per day."
  },
  {
    id: "ear",
    term: "Estimated Average Requirement (EAR)",
    definition:
      "The amount of a nutrient that meets the needs of about half of a healthy population group. It is used to estimate population needs, not as a personal target."
  },
  {
    id: "lrn",
    term: "Lower Reference Nutrient Intake (LRNI)",
    definition:
      "The amount of a nutrient that meets the needs of only a small proportion of a population group. Habitual intake below the LRNI is likely to be inadequate."
  },
  {
    id: "protein",
    term: "Protein",
    definition:
      "A nutrient made of amino acids. The body uses it for muscle, organs, skin, enzymes and many other jobs. Good UK sources include meat, fish, eggs, dairy, beans, lentils, tofu and soya."
  },
  {
    id: "essential-amino-acids",
    term: "Essential amino acids",
    definition:
      "The nine amino acids the body cannot make in sufficient amounts. They must come from food. Animal proteins and soya provide all nine; most plant foods are lower in one or two, which is why variety matters."
  },
  {
    id: "leucine",
    term: "Leucine",
    definition:
      "An essential amino acid that helps trigger muscle protein synthesis. Dairy, meat, fish, eggs, soya and whey are rich sources."
  },
  {
    id: "muscle-protein-synthesis",
    term: "Muscle protein synthesis (MPS)",
    definition:
      "The process the body uses to build new muscle protein. It rises after eating protein and after resistance exercise, and it is balanced over the day by muscle protein breakdown."
  },
  {
    id: "g-per-kg",
    term: "Grams per kilogram (g/kg)",
    definition:
      "A way to express nutrient needs relative to body weight. A 70 kg adult eating 1.6 g/kg takes in 112 g of protein a day (70 x 1.6)."
  },
  {
    id: "bmr",
    term: "Basal metabolic rate (BMR)",
    definition:
      "The energy your body uses while awake, resting and in a postabsorptive state, when food and physical activity have minimal influence. It comes from a standardised measure of metabolism and forms a major part of daily energy use."
  },
  {
    id: "tdee",
    term: "Total Daily Energy Expenditure (TDEE)",
    definition:
      "The total amount of energy you use in a day, often called total energy expenditure (TEE). It combines basal metabolic rate, physical activity and the thermic effect of food. Estimates often write it as BMR × PAL."
  },
  {
    id: "neat",
    term: "Non-exercise activity thermogenesis (NEAT)",
    definition:
      "The additional energy your body uses for spontaneous, non-volitional movement during everyday activities, such as fidgeting, maintaining posture and muscle tone. It does not include planned or volitional exercise."
  },
  {
    id: "physical-activity-level",
    term: "Physical activity level (PAL)",
    definition:
      "Physical activity level (PAL) expresses daily total energy expenditure as a multiple of basal metabolic rate. You calculate it as TEE divided by BMR, and you can estimate energy needs as PAL × BMR."
  },
  {
    id: "thermic-effect-of-food",
    term: "Thermic effect of food (TEF)",
    definition:
      "The energy your body uses to ingest, digest, absorb and metabolise food and nutrients. It varies with food composition, and it usually equates to about 10% of energy intake."
  },
  {
    id: "kilocalorie",
    term: "Kilocalorie (kcal)",
    definition:
      "A unit used to measure the energy value of food, usually called a calorie in everyday speech. One kilocalorie (1 kcal) equals 4.18 kilojoules (kJ). People often report energy expenditure and food energy in kcal."
  },
  {
    id: "serving-size",
    term: "Serving size",
    definition:
      "The amount of a food or drink that a label treats as one portion. UK labels give values per 100 g or 100 ml, and sometimes per portion. The manufacturer's idea of a portion may differ from yours."
  },
  {
    id: "calorie-deficit",
    term: "Calorie deficit",
    definition:
      "Eating fewer calories than you burn over time. A deficit is the underlying reason for weight loss, but the size of the deficit affects hunger, energy and muscle retention."
  },
  {
    id: "maintenance-calories",
    term: "Maintenance calories",
    definition:
      "The calorie intake that keeps body weight broadly stable over time. It is an estimate, and it changes with activity, body size and life circumstances."
  },
  {
    id: "macro-split",
    term: "Macro split",
    definition:
      "The share of daily calories coming from protein, carbohydrate and fat. Protein and carbohydrate provide about 4 kcal per gram, and fat provides about 9 kcal per gram."
  },
  {
    id: "bmi",
    term: "Body mass index (BMI)",
    definition:
      "Weight in kilograms divided by height in metres squared. It is a quick screening measure for weight categories, not a direct measure of body fat or health."
  },
  {
    id: "body-recomposition",
    term: "Body recomposition",
    definition:
      "Losing fat while gaining or keeping muscle at the same time. It usually needs resistance training, enough protein and a moderate calorie intake."
  },
  {
    id: "whey-concentrate",
    term: "Whey concentrate",
    definition:
      "A dairy protein powder with roughly 70 to 80 g of protein per 100 g. It usually costs less than isolate and contains a little lactose and fat."
  },
  {
    id: "whey-isolate",
    term: "Whey isolate",
    definition:
      "A filtered whey powder with roughly 85 to 90 g of protein per 100 g. It is lower in lactose and often more expensive than concentrate."
  },
  {
    id: "clear-whey",
    term: "Clear whey",
    definition:
      "A whey protein drink that is filtered to remove most fat and lactose, giving a light, juice-like texture. Protein per scoop varies by brand."
  },
  {
    id: "plant-protein",
    term: "Plant protein",
    definition:
      "Protein powder made from pea, soya, rice, hemp or blends. A blend can provide a broader amino acid profile than a single plant source."
  },
  {
    id: "cofid",
    term: "CoFID",
    definition:
      "The UK Composition of Foods Integrated Dataset, published by Public Health England and now maintained on GOV.UK. It is a reference source for the nutrient content of foods."
  },
  {
    id: "sacn",
    term: "SACN",
    definition:
      "The Scientific Advisory Committee on Nutrition, which advises UK health departments on nutrition and related health matters."
  },
  {
    id: "nice",
    term: "NICE",
    definition:
      "The National Institute for Health and Care Excellence, which produces UK guidance on health conditions, including weight management."
  },
  {
    id: "stone",
    term: "Stone",
    definition:
      "A UK unit of weight equal to 14 pounds, or about 6.35 kg. A person who weighs 12 stone weighs about 76.2 kg."
  }
];

function renderPage(page) {
  const fragmentPath = resolve(`src/pages/${page.file.replace(/\.html$/, "")}.main.html`);
  if (!existsSync(fragmentPath)) {
    throw new Error(`Missing fragment: ${fragmentPath}`);
  }

  let main = readFileSync(fragmentPath, "utf8").trim();
  main = main.replace(/\s*<nav aria-label="Breadcrumb"[\s\S]*?<\/nav>/, "");
  main = cleanCopy(main);

  if (page.faqs && main.includes("<!-- FAQ -->")) {
    main = main.replace("<!-- FAQ -->", faqMarkup(page.faqs));
  }
  main = main.replace("<!-- FAQ -->", "");

  if (page.quickAnswer && !main.includes('class="quick-answer')) {
    const marker = '<section data-calculator=';
    if (main.includes(marker)) {
      main = main.replace(marker, `${quickAnswerMarkup(page)}\n\n      ${marker}`);
    } else {
      const firstSectionEnd = main.indexOf("</section>");
      if (firstSectionEnd !== -1) {
        const insertAt = firstSectionEnd + "</section>".length;
        main = `${main.slice(0, insertAt)}\n\n      ${quickAnswerMarkup(page)}${main.slice(insertAt)}`;
      }
    }
  }

  const breadcrumb = breadcrumbMarkup(page.breadcrumb);
  if (breadcrumb) {
    main = main.replace(
      '<div class="container-page">',
      `<div class="container-page">\n      ${breadcrumb}`
    );
  }

  const canonical = pageUrl(page);
  const ogImage = page.hero ? `${SITE}${page.hero.src}` : OG_IMAGE;
  const ogImageType = page.hero ? "image/jpeg" : "image/png";
  const ogImageAlt = page.hero ? page.hero.alt : page.ogTitle;
  const isArticle = page.kind === "article";
  const ogType = isArticle ? "article" : "website";
  const robots = page.noindex
    ? "noindex,follow"
    : "index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1";
  const graph = buildGraph(page);

  const articleMeta = isArticle
    ? `  <meta property="article:published_time" content="${page.published}">
  <meta property="article:modified_time" content="${page.modified || MODIFIED}">
  <meta property="article:author" content="${BRAND}">
  <meta property="article:section" content="${page.section}">
${page.tags
  .map((tag) => `  <meta property="article:tag" content="${tag}">`)
  .join("\n")}
`
    : "";

  return `<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escapeHtml(page.title)}</title>
  <meta name="description" content="${escapeHtml(page.description)}">
  <link rel="canonical" href="${canonical}">
  <link rel="ard" type="application/json" href="${SITE}/.well-known/ard.json" title="Agentic Resource Discovery Manifest">
  <meta name="robots" content="${robots}">
  <meta name="author" content="${BRAND} editorial team">
  <meta name="theme-color" content="#0f766e">
  <link rel="icon" href="favicon.ico" sizes="any">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">
  <meta property="og:type" content="${ogType}">
  <meta property="og:site_name" content="${BRAND}">
  <meta property="og:title" content="${escapeHtml(page.ogTitle)}">
  <meta property="og:description" content="${escapeHtml(page.ogDescription)}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${ogImage}">
  <meta property="og:image:type" content="${ogImageType}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="${escapeHtml(ogImageAlt)}">
  <meta property="og:locale" content="en_GB">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${escapeHtml(page.ogTitle)}">
  <meta name="twitter:description" content="${escapeHtml(page.ogDescription)}">
  <meta name="twitter:image" content="${ogImage}">
${articleMeta}  <link rel="stylesheet" href="output.css">
  <script type="application/ld+json">
${JSON.stringify(graph, null, 2)}
  </script>
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>

  ${renderHeader(page)}

  <main id="main-content" tabindex="-1">
${main}
  </main>

  ${renderFooter()}

  ${page.kind === "calculator" ? '<script src="js/calculators.js" defer></script>' : ""}
  ${page.script ? `<script src="js/${page.script}" defer></script>` : ""}
</body>
</html>
`;
}

let written = 0;
for (const legacy of [
  "dist/blog.html",
  "dist/blog-protein-uk-guide.html",
  "dist/blog-protein-per-meal.html",
  "dist/blog-bmi-limitations.html",
  "dist/js/site.js"
]) {
  rmSync(resolve(legacy), { force: true });
}
for (const page of pages) {
  if (page.kind === "article") {
    const fragment = readFileSync(
      resolve(`src/pages/${page.file.replace(/\.html$/, "")}.main.html`),
      "utf8"
    );
    const text = fragment.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    page.wordCount = text.split(" ").filter(Boolean).length;
  }
  const html = relativizeLinks(cleanCopy(renderPage(page)), page.file);
  const output = resolve(`dist/${page.file}`);
  mkdirSync(dirname(output), { recursive: true });
  writeFileSync(output, html);
  written += 1;
}

// Hand the four new pages' front matter to scripts/build_schema.py, which
// builds their JSON-LD from this plus the visible page content. The handoff
// file is temporary and removed after the schema step.
const schemaFrontMatter = pages
  .filter((page) => page.schema === "part8")
  .map((page) => ({
    file: page.file,
    slug: page.slug,
    fragment: `src/pages/${page.file.replace(/\.html$/, "")}.main.html`,
    title: page.title,
    description: page.description,
    published: page.published,
    modified: page.modified,
    section: page.section,
    tags: page.tags,
    keywords: page.keywords,
    about: page.about,
    mentions: page.mentions,
    breadcrumb: page.breadcrumb,
    hero: page.hero,
    diagrams: page.diagrams,
    appName: page.appName
  }));
writeFileSync(
  resolve("dist/.schema-frontmatter.json"),
  `${JSON.stringify({ pages: schemaFrontMatter }, null, 2)}\n`
);

for (const file of ["llms.txt", "robots.txt"]) {
  copyFileSync(resolve("src", file), resolve("dist", file));
}
// Static lookup data for the interactive protein-by-weight chart.
mkdirSync(resolve("dist/data"), { recursive: true });
copyFileSync(
  resolve("src/data/protein-by-weight-uk.csv"),
  resolve("dist/data/protein-by-weight-uk.csv")
);
// sitemap.xml is generated afterwards by scripts/build_sitemap.py.

// Agentic Resource Discovery (ARD v0.91) manifest. Static JSON so agents can
// discover the site's agentic resources without parsing the HTML. ARD only
// accepts agent-discovery media types, so the manifest declares the site's AI
// catalog artifact rather than ordinary HTML pages.
const ardManifest = {
  entries: [
    {
      identifier: "urn:air:proteincalculator.uk:catalog:main",
      displayName: "proteincalculator.uk agent resource catalog",
      type: "application/ai-catalog+json",
      url: `${SITE}/.well-known/ard.json`,
      description:
        "Agentic Resource Discovery catalog published by proteincalculator.uk for AI agents and registries.",
      representativeQueries: [
        "discover the agentic resources published by proteincalculator.uk",
        "read the ARD catalog for the UK protein calculator site"
      ]
    }
  ]
};
const ardDir = resolve("dist/.well-known");
mkdirSync(ardDir, { recursive: true });
const ardJson = `${JSON.stringify(ardManifest, null, 2)}\n`;
writeFileSync(resolve(ardDir, "ard.json"), ardJson);
writeFileSync(resolve(ardDir, "ai-catalog.json"), ardJson);
console.log(
  `Generated ${written} pages in dist/ with llms.txt, robots.txt and ARD manifest`
);
