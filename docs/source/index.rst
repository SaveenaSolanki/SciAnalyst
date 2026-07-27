.. SciAnalyst documentation master file.

Welcome to SciAnalyst
=====================

**Scientific visualization, statistical analysis & adversarial guardrails — one import away.**

.. grid:: 2

   .. grid-item-card:: 🎨 40+ Publication Plots
      :link: api
      :link-type: ref
      :class-card: custom-card

      Raincloud, split heatmaps, state compass, critical difference,
      embedding scatter, UpSet, Sankey, molecular attribution, and more.
      All A4-optimised, CVD-safe, SVG with editable fonts.

   .. grid-item-card:: 🧭 Intelligent Chart Chooser
      :link: viz_guide
      :link-type: ref
      :class-card: custom-card

      Give SciAnalyst your data + question → get the optimal plot,
      statistical test, effect size, and code snippet. No more
      guessing which visualisation fits your experiment.

   .. grid-item-card:: 🛡️ Adversarial Guardrails
      :link: guardrails
      :link-type: ref
      :class-card: custom-card

      36 tests that catch pseudoreplication, causal overreach,
      missing assumptions. The system audits its own decisions
      — never publish p-values from folded pseudoreplicates again.

   .. grid-item-card:: 🧪 Bio Doctor
      :link: doctor
      :link-type: ref
      :class-card: custom-card

      15 common plotting errors diagnosed with biological explanations.
      Bar chart for small-n data? Paired data without lines? Rainbow
      colour map? SciAnalyst catches them and tells you how to fix.

---

Quick Start
-----------

Install:

.. code-block:: bash

   pip install scianalyst

Create a publication figure:

.. code-block:: python

   import scianalyst as sa

   df = sa.load_dataset("penguins")
   sa.raincloud(data=df, x="species", y="body_mass_g")
   sa.save("figure.svg")  # SVG with editable fonts, 600 DPI

Get an automatic analysis recommendation:

.. code-block:: python

   rec = sa.recommend_plot(df, question="Compare groups")
   print(rec.plot_type)        # → "box_violin_beeswarm"
   print(rec.statistical_test) # → "Kruskal-Wallis + Mann-Whitney U"
   print(rec.python_code)      # → ready-to-run code

.. toctree::
   :maxdepth: 2
   :caption: Getting Started

   installation
   quickstart

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   gallery/index
   api
   viz_guide
   doctor
   guardrails

.. toctree::
   :maxdepth: 1
   :caption: Reference

   cli
   api_reference
   release_notes

.. toctree::
   :maxdepth: 1
   :caption: Development

   contributing
   license

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
