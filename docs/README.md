# SciAnalyst Documentation Site

GitHub Pages site for SciAnalyst documentation.
Visit: https://saveenasolanki.github.io/SciAnalyst/

## Pages

- [`index.html`](index.html) — landing page with the plot gallery
- [`gallery.html`](gallery.html) — **Demo Gallery & CSV Analyst** (SciAnalyst chart):
  - 96 chart demos organised in 14 categories with proper names, descriptions,
    code samples and statistical pairings
  - Drag-and-drop **CSV analyst**: detects column types, computes statistics,
    recommends the right chart + statistical test (using the same design-first
    logic as StatTest), and renders charts live in the browser via Chart.js
    with 7 built-in demo datasets to try
- [`chooser.html`](chooser.html) — interactive Chart Chooser & Stats Chooser
  (implements the *Methods of Statistical Inference* decision tree and the
  Beloit College univariate tree; data in `js/trees.js`, generated from
  `scianalyst/scistats`)
- [`stattest.html`](stattest.html) — **StatTest: Statistical Inference Chooser**
  (expert-consultant wizard with demo-scenario prefills + 15 worked examples
  teaching how to choose the right statistical test)

## Design system

All pages share one coherent v2 palette (deep indigo header, violet `#6d28d9`
primary, sky `#0ea5e9` secondary) defined in `styles/main.css`.