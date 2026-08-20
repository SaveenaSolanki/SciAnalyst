SciAnalyst
==========

Scientific visualization, statistical analysis and adversarial guardrails —
one import away.

This is the **API documentation** for the SciAnalyst Python package. The
interactive demo gallery, CSV analyst and the StatTest inference chooser
run on `GitHub Pages <https://saveenasolanki.github.io/SciAnalyst/>`_.

.. toctree::
   :maxdepth: 2
   :caption: Contents

   gallery
   stattest
   plotting
   stattest_engine


.. raw:: html

   <div class="admonition tip">
   <p class="admonition-title">Interactive tools</p>
   <ul>
     <li><a href="https://saveenasolanki.github.io/SciAnalyst/gallery.html">Demo Gallery &amp; CSV Analyst</a></li>
     <li><a href="https://saveenasolanki.github.io/SciAnalyst/chooser.html">Chart &amp; Stats Chooser</a></li>
     <li><a href="https://saveenasolanki.github.io/SciAnalyst/stattest.html">StatTest inference chooser</a></li>
   </ul>
   </div>

Quick start
-----------

.. code-block:: python

   import scianalyst as sa

   df = sa.load_dataset("penguins")
   sa.raincloud(data=df, x="species", y="body_mass_g")
   sa.save("figure.svg")

   # StatTest — the expert statistical inference chooser
   rec = sa.stattest.recommend(
       question="Do the three treatments differ?",
       outcome_variable="y", outcome_type="continuous",
       predictor_variable="treatment", predictor_type="categorical",
       number_of_groups=3, independent_or_paired="independent",
       sample_size_total=60, experimental_unit="animal")
   print(rec.primary_test)      # welch_anova
