StatTest — Statistical Inference Chooser
========================================

``scianalyst.stattest`` is a deterministic statistical consulting engine:
scientific question → experimental design → experimental unit → outcome type
→ dependence → predictors → distribution → model → diagnostics → effect size
+ CI → multiple testing → visualization → interpretation.

Modes
-----

**Mode A — Test Chooser** (no data required)

.. code-block:: python

   import scianalyst as sa
   rec = sa.stattest.recommend(
       question="Do the three treatments differ?",
       outcome_variable="y", outcome_type="continuous",
       predictor_variable="treatment", predictor_type="categorical",
       number_of_groups=3, independent_or_paired="independent",
       sample_size_total=60, sample_size_by_group={"A":20,"B":20,"C":20},
       experimental_unit="animal")
   print(rec.primary_test)                  # welch_anova
   print(rec.posthoc)                       # games_howell
   print(rec.methods_sentence)              # manuscript-ready sentence
   print(rec.to_dict())                     # machine-readable JSON

**Mode B — Data-aware analysis**

.. code-block:: python

   res = sa.stattest.analyze(
       df, question="Does y differ across groups?",
       outcome="y", predictors=["group"], subject_identifier="subject",
       outcome_type="continuous", predictor_type="categorical",
       number_of_groups=3, independent_or_paired="independent",
       experimental_unit="animal")
   res["execution"]      # fitted test, effect sizes, CIs, post-hoc, diagnostics
   res["report"]         # manuscript-style report

Guiding principles
------------------

* The design and estimand come first — never "is the data normal?"
* Welch's t-test is the default (no equal-variance F-test gate).
* Normality is judged from residuals/diagnostics, not a Shapiro binary gate.
* Paired ≠ independent; the experimental unit determines inferential n.
* Sparse tables → Fisher; many tests → FDR; censored data → survival methods.
