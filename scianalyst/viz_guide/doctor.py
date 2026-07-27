"""BioPlot Doctor -- Why Your Plot Is Wrong And How To Fix It.

A biologically-aware diagnostic system that takes your data + question + attempted plot
and tells you exactly what's wrong, why it's wrong biologically, and how to fix it.

The core philosophy: start with the biological question, not the plotting code.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
import pandas as pd
import numpy as np


# =============================================================================
# COMMON PLOTTING ERRORS -- CATALOGUE
# =============================================================================

@dataclass
class PlotError:
    error_id: str
    title: str
    symptom: str
    why_biologically_wrong: str
    how_to_fix: str
    severity: Literal["critical", "major", "minor", "cosmetic"]
    frequency: Literal["very_common", "common", "rare"]
    better_plot: str = ""
    better_code: str = ""


COMMON_ERRORS: list[PlotError] = [
    # ---- BAR CHART ABUSE ----
    PlotError(
        error_id="E01",
        title="Bar chart for small-n continuous data",
        symptom="Showing mean ? SEM as a bar chart for n < 10 per group",
        why_biologically_wrong="Bar charts hide distribution shape, outliers, and bimodality. "
            "With n < 10, every data point matters -- a single outlier can shift the mean "
            "dramatically, but a bar chart won't show this. SEM makes the error bars look "
            "small (SEM = SD/?n), falsely inflating apparent precision. Nature journals "
            "explicitly forbid this (Weissgerber et al., 2015, PLOS Biol 13:e1002128).",
        how_to_fix="Show ALL individual data points as dots overlaid on the bar. "
            "Better: replace the bar entirely with a box plot + beeswarm or raincloud plot. "
            "Use SD (not SEM) for descriptive error bars.",
        severity="critical",
        frequency="very_common",
        better_plot="raincloud, box_violin_beeswarm, stripplot",
        better_code="sa.raincloud(data, x='group', y='value')",
    ),
    PlotError(
        error_id="E02",
        title="Bar chart for paired before/after data",
        symptom="Two separate bars for 'before' and 'after' with no pairing lines",
        why_biologically_wrong="The paired structure IS the biology. A before/after design "
            "means each subject is its own control. Separate bars discard this information, "
            "reducing statistical power. The between-subject variance (which you remove by "
            "pairing) may be larger than the treatment effect, making the unpaired test "
            "non-significant while the paired test is highly significant.",
        how_to_fix="Use a paired dot plot with connecting lines. Every subject gets one line. "
            "This immediately shows direction, magnitude, and consistency of the response.",
        severity="critical",
        frequency="very_common",
        better_plot="paired_dot, slopegraph, dumbbell, raincloud+paired",
        better_code="sa.paired_dot(data, x='time', y='value', subject='subject_id')",
    ),

    # ---- PSEUDOREPLICATION ----
    PlotError(
        error_id="E03",
        title="Treating CV folds as independent replicates",
        symptom="ML benchmark paper: 'Model A significantly outperforms Model B (p < 0.001, "
            "n = 500 measurements from 10 datasets ? 5 folds ? 10 seeds)'",
        why_biologically_wrong="Folds and seeds from the same dataset share biological signal. "
            "They are NOT independent. Each dataset is one independent sample of a biological "
            "condition. Treating 500 fold?seed measurements as 500 independent observations "
            "inflates the effective sample size by 50?, producing p-values that are "
            "artificially low by orders of magnitude.",
        how_to_fix="Aggregate within dataset first. Use dataset-level paired comparisons "
            "(n = number of datasets, not number of rows). Report the number of datasets.",
        severity="critical",
        frequency="very_common",
        better_plot="critical_difference, dumbbell, win_tie_loss",
        better_code="sa.critical_difference(mean_ranks, labels)",
    ),
    PlotError(
        error_id="E04",
        title="Technical replicates plotted as independent points",
        symptom="Showing 3 technical replicates from each of 2 biological replicates "
            "as 6 independent points per group",
        why_biologically_wrong="Technical replicates measure the same biological sample "
            "multiple times. They reflect measurement noise, not biological variation. "
            "Pooling them inflates n and creates false confidence. The biological replicate "
            "is the true experimental unit.",
        how_to_fix="Average technical replicates within each biological replicate. "
            "Plot biological replicates as large symbols, technical replicates as small "
            "transparent points connected to their biological replicate mean (SuperPlot).",
        severity="critical",
        frequency="common",
        better_plot="superplot or nested dot plot",
        better_code="See Lord et al., 2020, J Cell Sci 133:jcs239137",
    ),

    # ---- COLOUR CRIMES ----
    PlotError(
        error_id="E05",
        title="Rainbow/jet colour map",
        symptom="Using matplotlib's default 'jet' or 'rainbow' colormap for a heatmap",
        why_biologically_wrong="Rainbow maps are perceptually non-uniform: equal data steps "
            "produce unequal perceptual steps. Yellow bands dominate visually, creating "
            "artificial boundaries where none exist in the data. 8% of men have red-green "
            "colour blindness and cannot read rainbow maps. The visual distortion can exceed "
            "7% of the displayed data range (Crameri et al., 2020, Nat Commun 11:5444).",
        how_to_fix="Use a perceptually uniform sequential map (batlow, viridis, cividis) "
            "for continuous data, or a diverging map (vik, broc) for data centred at zero.",
        severity="major",
        frequency="very_common",
        better_plot="batlow (Crameri), viridis, cividis",
    ),
    PlotError(
        error_id="E06",
        title="Red-green colour coding",
        symptom="Using red for 'treatment' and green for 'control' (or vice versa)",
        why_biologically_wrong="Red-green colour blindness (deuteranopia) affects ~8% of men. "
            "Red and green with similar lightness become indistinguishable. Since ~90% of "
            "reviewers are not colour-blind, they will never notice the problem. But the "
            "affected readers cannot interpret your figure.",
        how_to_fix="Use a CVD-safe palette: Okabe-Ito, Tol, or Nature palette. "
            "If you must use red and green, add shapes or patterns as redundant encoding.",
        severity="major",
        frequency="very_common",
        better_plot="Okabe-Ito palette in SciAnalyst",
    ),

    # ---- STATISTICAL ERRORS ----
    PlotError(
        error_id="E07",
        title="Asterisks without defining them",
        symptom="'*p < 0.05' in figure legend but no definition of *, **, ***",
        why_biologically_wrong="Without defined thresholds, asterisks are ambiguous. "
            "Some journals use *p<0.05, **p<0.01, ***p<0.001; others use *p<0.01. "
            "The absence of exact p-values prevents readers from assessing evidence strength.",
        how_to_fix="Define every symbol: '*p < 0.05, **p < 0.01, ***p < 0.001, ****p < 0.0001'. "
            "Better: report exact p-values alongside asterisks.",
        severity="minor",
        frequency="common",
    ),
    PlotError(
        error_id="E08",
        title="Error bars not defined",
        symptom="Plot shows error bars but legend says 'error bars represent mean ? SEM' "
            "-- or worse, no definition at all",
        why_biologically_wrong="SEM and SD communicate fundamentally different things. "
            "SD = spread of the population. SEM = precision of the mean estimate. "
            "SEM is always smaller than SD for n > 1. Without definition, the reader "
            "doesn't know whether the bars describe the data or the estimate.",
        how_to_fix="Always define: 'Error bars represent mean ? SD' (descriptive) or "
            "'Error bars represent mean ? SEM' (inferential) or "
            "'Error bars represent 95% CI' (preferred for comparisons).",
        severity="major",
        frequency="very_common",
    ),
    PlotError(
        error_id="E09",
        title="Box plot elements not defined",
        symptom="Box plot shown but reader doesn't know what the whiskers mean",
        why_biologically_wrong="Box plots have multiple conventions: Tukey (1.5?IQR), "
            "min/max, 10th/90th percentile, SD whiskers. Without definition, the "
            "visual impression of 'outliers' depends on an unknown whisker rule.",
        how_to_fix="Define: 'Centre line, median; box limits, upper and lower quartiles "
            "(IQR); whiskers, 1.5? IQR; points beyond whiskers, outliers.'",
        severity="minor",
        frequency="common",
    ),

    # ---- VISUAL LIES ----
    PlotError(
        error_id="E10",
        title="3D plots for 2D data",
        symptom="3D bar chart or 3D pie chart",
        why_biologically_wrong="3D perspective distorts value perception. The front bars "
            "appear larger than back bars even when values are identical. The rotation "
            "angle can hide or exaggerate differences. 3D adds no biological information.",
        how_to_fix="Use 2D plots. For three variables, use colour, size, or faceting.",
        severity="critical",
        frequency="rare",
    ),
    PlotError(
        error_id="E11",
        title="Y-axis not starting at zero for bar charts",
        symptom="Bar chart with y-axis starting at 0.5 instead of 0",
        why_biologically_wrong="Bar charts imply magnitude through bar length. "
            "Truncating the y-axis visually exaggerates small differences. "
            "A 2% difference becomes a 40% bar-height difference. This is "
            "misleading and widely criticised.",
        how_to_fix="Start bar charts at 0. Exception: if showing differences from "
            "baseline, clearly label and explain.",
        severity="major",
        frequency="common",
    ),
    PlotError(
        error_id="E12",
        title="Pie chart with >3 categories",
        symptom="Pie chart with 6 categories in similar-sized slices",
        why_biologically_wrong="Humans judge angles and areas poorly. Comparing slices "
            "of similar size is cognitively hard. Bar charts with the same data allow "
            "precise comparison along a common axis.",
        how_to_fix="Replace with horizontal bar chart. If the message is 'part of a whole', "
            "use a 100% stacked bar or treemap.",
        severity="major",
        frequency="common",
        better_plot="horizontal bar, stacked bar, treemap",
    ),

    # ---- OVERPLOTTING ----
    PlotError(
        error_id="E13",
        title="Scatter plot with 50,000 overlapping points",
        symptom="Dense scatter plot where individual points merge into a black blob",
        why_biologically_wrong="Overplotted points hide density structure: you can't tell "
            "whether the centre has 10 or 10,000 points. Outliers vanish into the mass.",
        how_to_fix="Use hexbin (2D histogram), 2D density contours, or rasterised scatter "
            "with transparency. Subsample only if you explicitly report the subsampling.",
        severity="major",
        frequency="common",
        better_plot="hexbin, 2D density, contour plot",
    ),
    PlotError(
        error_id="E14",
        title="Line plot with too many lines",
        symptom="50+ lines on a single time-series plot, all in different colours",
        why_biologically_wrong="The human visual system can track ~5-7 lines simultaneously. "
            "With 50+ lines, the figure becomes a spaghetti mess. The reader cannot "
            "extract any biological conclusion.",
        how_to_fix="Use faceting (small multiples), highlight the mean/median trajectory "
            "with a thick line and show individual lines as thin, translucent, or use "
            "a confidence band around the mean.",
        severity="major",
        frequency="common",
        better_plot="faceted line plot, mean ? CI ribbon + few individual traj.",
    ),

    # ---- BIOLOGICAL CONTEXT ----
    PlotError(
        error_id="E15",
        title="Ignoring biological context in drug combination plots",
        symptom="Showing synergy scores without the cell line, tissue, or disease context",
        why_biologically_wrong="The SAME drug pair can be synergistic in one cell line "
            "and antagonistic in another. Plotting aggregated scores across contexts "
            "hides this context dependence, which is often the most biologically "
            "informative signal.",
        how_to_fix="Always show context as colour, facet, or separate panel. "
            "Consider a Context ? Pair synergy matrix heatmap.",
        severity="critical",
        frequency="common",
        better_plot="contextual synergy matrix, context-switch atlas",
    ),
]


# =============================================================================
# BIOLOGICAL QUESTION -> PLOT DECISION ENGINE
# =============================================================================

@dataclass
class BioProblem:
    """A biological question mapped to its optimal solution."""

    problem_statement: str
    biological_question: str
    data_you_need: str
    what_to_check_first: str
    recommended_plot: str
    why_this_plot: str
    statistical_test: str
    effect_size: str
    common_mistake: str
    code_example: str = ""
    interpretation_guide: str = ""


# The heart of the matter: biological questions -> solutions
BIO_PROBLEMS: list[BioProblem] = [
    BioProblem(
        problem_statement="Does Drug A + Drug B work better together than alone?",
        biological_question="Is the combination synergistic, additive, or antagonistic?",
        data_you_need="Drug A dose, Drug B dose, response (viability, IC50, synergy score), "
            "cell line, disease context, replicate measurements",
        what_to_check_first="Distinguish synergy metrics (Bliss vs Loewe vs HSA vs ZIP). "
            "Check dose dependence: synergy at high doses may be toxicity. "
            "Check context dependence: same pair may differ across cell lines.",
        recommended_plot="Synergy landscape (dose ? dose contour plot) + "
            "Perturbation State Compass (state-transition geometry)",
        why_this_plot="The contour plot shows synergy across all dose combinations "
            "simultaneously. The State Compass shows whether the combination moves "
            "the biological state toward the desired therapeutic state. Together, "
            "they answer the mechanistic 'why' not just the correlational 'what'.",
        statistical_test="Excess-over-additivity test: bootstrap CI on (observed - expected). "
            "Mixed-effects model: synergy ~ dose_A * dose_B + (1|cell_line). "
            "FDR correction across multiple dose combinations.",
        effect_size="Maximum synergy with 95% CI. Proportion of dose matrix where "
            "synergy significantly exceeds additivity.",
        common_mistake="E01 (bar chart for synergy scores), E05 (rainbow heatmap), "
            "E15 (ignoring cell-line context). Also common: reporting a single "
            "synergy score that averages over doses where the effect may reverse.",
        code_example="sa.state_compass(disease, healthy, drug_a, drug_b, combo_pred)",
        interpretation_guide="If the combination endpoint is closer to 'healthy' than "
            "either monotherapy -> evidence of rescue. If it overshoots -> possible "
            "toxicity. If orthogonal -> off-target effect.",
    ),
    BioProblem(
        problem_statement="Does this new featurizer/representation beat the existing ones?",
        biological_question="Is representation A better than representations B, C, D?",
        data_you_need="For each representation: performance scores across multiple "
            "datasets, ideally with multiple seeds/folds. Columns: dataset, "
            "representation, metric, seed, fold.",
        what_to_check_first="Are you averaging over folds/seeds correctly? "
            "(DO NOT treat 50 fold measurements as 50 independent samples.) "
            "Check paired structure: every representation evaluated on the "
            "SAME datasets?",
        recommended_plot="Critical difference diagram + dumbbell plot (A vs B) + "
            "win-tie-loss matrix (all pairs). Split-triangle heatmap for complementarity.",
        why_this_plot="Critical difference shows which representations are statistically "
            "indistinguishable. Dumbbell shows effect size per dataset. "
            "Win-tie-loss gives the head-to-head summary. "
            "Split heatmap shows whether representations capture similar information.",
        statistical_test="Friedman test (matched by dataset) + Nemenyi post-hoc. "
            "Pairwise: Wilcoxon signed-rank with Benjamini-Hochberg correction.",
        effect_size="Median paired ? metric. Rank-biserial correlation. "
            "Win rate (proportion of datasets where A > B).",
        common_mistake="E03 (pseudoreplication: treating fold?seed as independent). "
            "E07 (asterisks without defining). "
            "Also common: reporting 'representation A is best' without testing "
            "whether the advantage is significant.",
        code_example="sa.critical_difference(mean_ranks, labels)\nsa.win_tie_loss(wins_matrix, models, models)",
        interpretation_guide="If the CD line connects top representations, they are "
            "statistically indistinguishable. Report 'CDI and GROVER achieved "
            "comparable performance' rather than 'CDI is the best'.",
    ),
    BioProblem(
        problem_statement="Does the treatment change gene/protein expression?",
        biological_question="Which genes are differentially expressed between conditions?",
        data_you_need="Gene-level expression matrix + condition labels + "
            "p-values (raw and adjusted) + log2 fold changes. "
            "Columns: gene, log2FC, pvalue, padj, condition.",
        what_to_check_first="Verify the DE method used (DESeq2, edgeR, limma). "
            "Check whether counts or normalised values were used. "
            "Confirm FDR threshold. Check for known batch effects.",
        recommended_plot="Volcano plot (log2FC vs ?log10 adjusted p-value) + "
            "heatmap of top DE genes (clustered, Z-scored)",
        why_this_plot="Volcano plot shows magnitude vs significance for ALL genes. "
            "The heatmap shows expression patterns of the most significant genes, "
            "revealing co-regulation and sample clustering.",
        statistical_test="Wald test or moderated t-test per gene (from DE tool). "
            "Benjamini-Hochberg FDR across all genes. "
            "Gene-set enrichment: Fisher's exact test or GSEA.",
        effect_size="log2 fold change with standard error. "
            "Proportion of genes with |log2FC| > threshold and FDR < 0.05.",
        common_mistake="Using raw p-values instead of FDR-adjusted. "
            "E05 (rainbow heatmap). E11 (ignoring gene-name label overlap). "
            "Also: volcano with too many labelled genes (unreadable).",
        code_example="sa.volcano(data, log2FC='log2FoldChange', padj='padj')",
        interpretation_guide="Don't interpret every FDR-significant gene as biologically "
            "important. Check effect size: a gene with log2FC=0.2 and FDR=0.0001 "
            "is statistically significant but may be biologically irrelevant.",
    ),
    BioProblem(
        problem_statement="Is my ML model well calibrated?",
        biological_question="Does predicted probability match observed frequency?",
        data_you_need="For each prediction: true label, predicted probability. "
            "Best with held-out test set or cross-validation.",
        what_to_check_first="Check class distribution. Severe imbalance makes "
            "calibration assessment tricky (use stratified bins). "
            "Ensure predictions are from held-out data, not training data.",
        recommended_plot="Reliability diagram (calibration curve) + histogram of "
            "predicted probabilities at bottom",
        why_this_plot="The reliability diagram shows exactly where calibration fails "
            "(systematic over-confidence or under-confidence). The histogram "
            "shows whether predictions concentrate near 0.5 or at extremes.",
        statistical_test="Expected Calibration Error (ECE) with bootstrap CI. "
            "Hosmer-Lemeshow test. Brier score decomposition.",
        effect_size="ECE: mean |predicted_prob - observed_freq| per bin. "
            "Calibration slope (1.0 = perfect).",
        common_mistake="Using accuracy on imbalanced data. "
            "Plotting calibration on training data (always overconfident). "
            "Also: too few bins (hides miscalibration patterns) or too many "
            "(noisy estimates).",
    ),
    BioProblem(
        problem_statement="Does this biomarker predict patient outcome?",
        biological_question="Is there an association between biomarker level and survival?",
        data_you_need="For each patient: biomarker value, survival time, event indicator "
            "(1 = death/relapse, 0 = censored), optimal cutoff if using stratification.",
        what_to_check_first="Check proportional hazards assumption. "
            "Determine optimal cutoff (don't use median -- use maximally selected "
            "log-rank statistics with correction). Check for overfitting the cutoff.",
        recommended_plot="Kaplan-Meier curves (high vs low biomarker) + at-risk table + "
            "forest plot for multivariate Cox model",
        why_this_plot="KM curves directly show the survival experience of each group. "
            "The at-risk table is MANDATORY for journals. Forest plot shows "
            "biomarker effect adjusted for confounders.",
        statistical_test="Log-rank test (for KM comparison). "
            "Cox proportional hazards regression (for adjusted hazard ratio). "
            "Schoenfeld residuals test (for PH assumption).",
        effect_size="Hazard ratio with 95% CI. Median survival per group. "
            "Time-dependent AUC for discrimination.",
        common_mistake="E01 (bar chart of median survival -- loses all time-to-event info). "
            "No at-risk table (required by Nature/Science/Cell). "
            "Also: data-adaptive cutoff without correction for multiple testing.",
    ),
    BioProblem(
        problem_statement="Are two groups biologically different?",
        biological_question="Does treatment A differ from control on measured outcome?",
        data_you_need="Group labels + continuous outcome values. "
            "Subject IDs if paired. Batch information if available.",
        what_to_check_first="Independent or paired? Check for obvious pairing variables "
            "(subject ID, before/after, matched pairs). "
            "Check normality (Shapiro-Wilk) and variance homogeneity (Levene).",
        recommended_plot="Raincloud plot (violin + box + individual points) + "
            "paired lines if applicable",
        why_this_plot="Violin shows full density (bimodality! skew!). "
            "Box shows median + IQR. Individual points prevent over-interpretation "
            "of density shape. Paired lines show every subject's trajectory.",
        statistical_test="Two groups, unpaired, normal: Welch's t-test. "
            "Two groups, unpaired, non-normal: Mann-Whitney U. "
            "Two groups, paired: Wilcoxon signed-rank (or paired t-test if normal). "
            ">2 groups: Kruskal-Wallis + Dunn post-hoc (or ANOVA + Tukey if normal).",
        effect_size="Cohen's d (normal) or rank-biserial correlation (non-normal). "
            "Median paired difference with 95% CI (paired).",
        common_mistake="E01 (bar chart), E02 (no pairing lines), "
            "E08 (undefined error bars). "
            "Also: using t-test for >2 groups without correction.",
        code_example="sa.raincloud(data, x='group', y='value', paired=is_paired)",
        interpretation_guide="Report effect size with CI, not just p-value. "
            "'p = 0.03' with d = 0.2 means 'probably real but tiny'. "
            "'p = 0.03' with d = 0.8 means 'large and probably real'.",
    ),
    BioProblem(
        problem_statement="How do multiple molecular representations compare?",
        biological_question="Are representations redundant or complementary?",
        data_you_need="Each representation's embedding vectors across a diverse "
            "molecule set. Columns: molecule_id + one column per representation "
            "(embedding vector or performance score per dataset).",
        what_to_check_first="Are embeddings comparable (same dimensionality)? "
            "If dimensions differ, use CKA similarity. "
            "Are representations evaluated on the SAME molecules?",
        recommended_plot="Split-triangle dual heatmap (upper = Pearson, lower = CKA) + "
            "representation constellation (MDS + similarity edges)",
        why_this_plot="Split heatmap simultaneously shows linear (Pearson) and "
            "nonlinear (CKA) similarity in one figure. The constellation plots "
            "representations as nodes with similarity as edges -- an intuitive "
            "'map' of representation space.",
        statistical_test="Mantel test: correlation between representation similarities. "
            "Friedman + Nemenyi for performance comparison. "
            "Mutual information estimation for nonlinear dependency.",
        effect_size="Pairwise CKA similarity. Mutual information. "
            "Unique information contribution (how much does this representation "
            "add beyond others?).",
        common_mistake="E05 (rainbow on similarity matrix). E03 (pseudoreplication "
            "if comparing performance across cross-validation folds). "
            "Also: reporting Pearson r without checking linearity assumption.",
        code_example="sa.split_heatmap(data, upper='pearson', lower='spearman')",
        interpretation_guide="High similarity (r > 0.9, CKA > 0.95) suggests redundancy. "
            "Low similarity suggests complementarity. The constellation isolates "
            "each representation's 'neighbourhood'.",
    ),
    BioProblem(
        problem_statement="What causes the observed phenotype/disease state?",
        biological_question="Which pathways/mechanisms are driving the biological state?",
        data_you_need="Signed causal KG (SIGNOR, OmniPath, CollecTRI) + "
            "gene expression or proteomics data + drug targets. "
            "Columns: source, target, sign (activates/inhibits), confidence.",
        what_to_check_first="KG coverage: are your genes/targets in the KG? "
            "Sign balance: are activating and inhibitory edges correctly annotated? "
            "Beware: KG literature bias towards well-studied proteins.",
        recommended_plot="Signed Causal Convergence Map (multi-layer KG from Drug -> "
            "Target -> Pathway -> Regulator -> Disease) + "
            "Pathway Interaction Compass (convergence vs complementarity)",
        why_this_plot="These are the ONLY plot types that show signed causal paths "
            "from each drug through biological mechanisms to convergence or "
            "contradiction. They reveal WHY, not just WHAT.",
        statistical_test="Permutation test: shuffle drug-target assignments -> recompute "
            "convergence score. Network enrichment: Fisher's exact test on "
            "KG-annotated gene sets.",
        effect_size="Convergence score (shared target pathways weighted by KG evidence). "
            "Complementarity score (distinct but functionally related pathways).",
        common_mistake="E15 (ignoring context). Assuming KG directionality is always "
            "correct (KG errors propagate to conclusions). "
            "Also: conflating KG-supported convergence with experimental proof.",
    ),
    BioProblem(
        problem_statement="Is the combination dose-dependent?",
        biological_question="How does synergy change with concentration?",
        data_you_need="Drug A dose, Drug B dose, synergy score, "
            "cell viability, toxicity threshold, replicate measurements",
        what_to_check_first="At high doses, 'synergy' may be toxicity. "
            "Check: does synergy reverse at high doses? "
            "Are there dose regions with no experimental data?",
        recommended_plot="2D Dose-Synergy Landscape (contour plot, NOT 3D surface) + "
            "toxicity overlay (hatched region) + uncertainty overlay (opacity)",
        why_this_plot="2D contour is readable, reproducible, and precise. "
            "Adding toxicity overlay answers THE critical question: "
            "'Is this synergy real or is it toxicity?' "
            "Uncertainty overlay shows where to trust the prediction.",
        statistical_test="Bootstrap test per dose: H0: synergy=0 with FDR across doses. "
            "Test whether synergy in region A > synergy in region B.",
        effect_size="Maximum synergy with 95% CI. "
            "AUC of synergy landscape. "
            "Volume of dose space with significant synergy.",
        common_mistake="E05 (rainbow), E10 (3D surface with perspective distortion). "
            "E13 (overplotting experimental points without density). "
            "Also: reporting synergy at a single optimal dose when the effect "
            "may be restricted to a narrow dose window.",
    ),
    BioProblem(
        problem_statement="Does the embedding space have meaningful biological structure?",
        biological_question="Do samples cluster by known biological groups?",
        data_you_need="High-dimensional data (features ? samples) + "
            "known group labels (cell type, treatment, disease). "
            "Consider: PCA first, then UMAP or t-SNE.",
        what_to_check_first="Scale features before PCA (Z-score). "
            "PCA does NOT know labels -- clusters are driven by data variance. "
            "UMAP can create clusters even from random noise with small n. "
            "Check: set random_state for reproducibility.",
        recommended_plot="Embedding scatter with marginal densities (top + right) + "
            "convex hulls or confidence ellipses per group",
        why_this_plot="Marginal densities show distribution separation along each axis. "
            "Convex hulls show the EXTENT of each group (not just centroid). "
            "Together, they reveal both separation and overlap.",
        statistical_test="PERMANOVA for multivariate group separation. "
            "Silhouette score for cluster cohesion. "
            "Procrustes analysis for embedding stability.",
        effect_size="R2 (variance explained by groups). "
            "Silhouette width per group. "
            "Overlap coefficient between group hulls.",
        common_mistake="E13 (overplotting with 50K points). E05 (rainbow). "
            "Also: inferring that visual cluster separation proves biological "
            "distinctness. PCA/UMAP can exaggerate or create clusters.",
        code_example="sa.embedding_scatter(X, y=groups, marginal='density')",
        interpretation_guide="Describe overlap honestly: 'Groups A and B show partial "
            "separation along PC1, with substantial overlap' rather than "
            "'The embedding clearly separates the groups.'",
    ),
]


# =============================================================================
# DATA STRUCTURE -> PLOT DECISION MATRIX
# =============================================================================

@dataclass
class DataToPlot:
    """Given your data's structure, what should you plot?"""

    data_shape: str
    example: str
    plot_type: str
    why: str
    code: str
    caution: str


DATA_PATTERNS: list[DataToPlot] = [
    DataToPlot(
        data_shape="One continuous variable, one categorical (2 groups)",
        example="control vs treatment, before vs after",
        plot_type="Raincloud or Box + Violin + Beeswarm",
        why="Full distribution + individual points. Essential for n < 10.",
        code="sa.raincloud(data, x='group', y='value')",
        caution="If paired (before/after same subject), use paired_dot or add paired=True.",
    ),
    DataToPlot(
        data_shape="One continuous variable, one categorical (3+ groups)",
        example="dose response: 0 ?M, 1 ?M, 10 ?M, 100 ?M",
        plot_type="Box + Violin + Beeswarm",
        why="Violin shows distribution shape changes across doses.",
        code="sa.box_violin_beeswarm(data, x='dose', y='response')",
        caution="Check for monotonic trend first. If ordinal, consider a line plot.",
    ),
    DataToPlot(
        data_shape="One continuous variable, two categorical (paired structure)",
        example="20 patients, before + after treatment",
        plot_type="Paired dot plot or Raincloud + paired lines",
        why="Connecting lines show each subject's trajectory.",
        code="sa.paired_dot(data, x='time', y='value', subject='patient_id')",
        caution="If subjects are NOT matched, don't connect them.",
    ),
    DataToPlot(
        data_shape="Two continuous variables",
        example="gene expression vs protein abundance, predicted vs observed",
        plot_type="Scatter + regression line + confidence band",
        why="Shows relationship, outliers, and confidence simultaneously.",
        code="sa.scatter_regression(data, x='predicted', y='observed')",
        caution="Check linearity. If non-linear, use Spearman or loess smooth.",
    ),
    DataToPlot(
        data_shape="Many continuous variables (correlation structure)",
        example="multi-omics features, multiple metrics, multiple representations",
        plot_type="Pair matrix or Split-triangle heatmap",
        why="Pair matrix shows all pairwise relationships. "
            "Split heatmap compresses this into one figure for >8 variables.",
        code="sa.pair_matrix(data)\nsa.split_heatmap(data, upper='pearson', lower='spearman')",
        caution="With >10 variables, pair matrix becomes too large. Use split heatmap.",
    ),
    DataToPlot(
        data_shape="Many models ? datasets ? metrics",
        example="ML benchmark: 5 representations ? 15 datasets ? 3 metrics",
        plot_type="Critical difference diagram + Win-tie-loss matrix",
        why="CD diagram shows statistical significance of rankings. "
            "WTL matrix shows head-to-head wins for every pair.",
        code="sa.critical_difference(ranks, labels)\nsa.win_tie_loss(matrix, rows, cols)",
        caution="Paired by dataset! Do NOT treat every fold as independent.",
    ),
    DataToPlot(
        data_shape="Many variables, known group structure",
        example="gene expression in disease vs healthy",
        plot_type="Heatmap with hierarchical clustering + column annotations",
        why="Clustered heatmap reveals co-expression patterns and sample groups.",
        code="sns.clustermap(data, z_score=1, cmap='RdBu_r')",
        caution="Z-score normalise rows. Don't show all 20,000 genes -- select top variable.",
    ),
    DataToPlot(
        data_shape="Time or ordinal x, continuous y, multiple subjects",
        example="growth curve, learning curve, treatment over time",
        plot_type="Line plot + error ribbon + individual trajectories (faint)",
        why="Mean trajectory + uncertainty + individual variation in one plot.",
        code="sa.lineplot_ribbon(data, x='time', y='value', hue='group')",
        caution="Don't connect time points with equal spacing if time intervals are unequal.",
    ),
    DataToPlot(
        data_shape="Latent embeddings + group labels",
        example="PCA/UMAP of single-cell data, chemical space",
        plot_type="Embedding scatter + marginal densities + optional convex hulls",
        why="Full view of data structure with distribution per axis.",
        code="sa.embedding_scatter(X, y=labels, marginal='density')",
        caution="UMAP can create false clusters. Use PCA first to check global structure.",
    ),
    DataToPlot(
        data_shape="Survival time + event indicator + group",
        example="high vs low biomarker, treatment vs control",
        plot_type="Kaplan-Meier curves + at-risk table",
        why="Required by Nature/Science/Cell. At-risk table is mandatory.",
        code="sa.kaplan_meier(data, time='survival', event='died', group='treatment')",
        caution="Check proportional hazards before reporting hazard ratio.",
    ),
    DataToPlot(
        data_shape="Synergy scores at multiple dose pairs",
        example="Drug A (0.1-100 ?M) ? Drug B (0.1-100 ?M)",
        plot_type="2D dose-response contour (NOT 3D surface) + toxicity overlay",
        why="2D contour preserves quantitative accuracy. 3D distorts perspective.",
        code="sa.synergy_landscape(dose_A, dose_B, synergy, toxicity_threshold=0.8)",
        caution="NEVER use 3D surface plots. Always show experimental data points.",
    ),
    DataToPlot(
        data_shape="Drug A targets + Drug B targets + signed KG",
        example="EGFR targets + MET targets + SIGNOR pathways",
        plot_type="Signed Causal Convergence Map or Pathway Interaction Compass",
        why="Only format that shows signed causal paths and convergence simultaneously.",
        code="sa.evidence_network(edges, node_labels)",
        caution="KG incompleteness: missing edges do not mean no relationship.",
    ),
    DataToPlot(
        data_shape="Sets/overlaps of multiple groups",
        example="genes upregulated in condition A, B, C, D",
        plot_type="UpSet plot (NOT Venn diagram for >3 sets)",
        why="UpSet scales to any number of sets. Venn becomes unreadable at 4+.",
        code="sa.upset_plot(sets_dict)",
        caution="UpSet shows intersection SIZES. For membership details, use heatmap.",
    ),
]


# =============================================================================
# PUBLIC API
# =============================================================================

def diagnose(data: pd.DataFrame, question: str = "", plot_type: str = "") -> list[dict]:
    """Diagnose potential issues with your data + question + plot choice.
    
    Parameters
    ----------
    data : pd.DataFrame
        Your dataset.
    question : str
        What biological question you're trying to answer.
    plot_type : str
        What plot you're planning to use.
    
    Returns
    -------
    list[dict]
        Potential issues found, with fixes.
    """
    issues = []
    n = len(data)
    num_cols = data.select_dtypes(include=[np.number]).columns
    cat_cols = data.select_dtypes(exclude=[np.number]).columns
    
    # Check sample size
    if n < 5:
        issues.append({
            "severity": "critical",
            "issue": f"Only {n} observations. Most statistical tests require n ? 5-10.",
            "fix": "Consider descriptive statistics only. No inferential tests.",
        })
    
    # Check for bar chart on small data
    if plot_type in ("bar", "barplot"):
        for col in num_cols[:3]:
            per_group = data.groupby(cat_cols[0])[col].count() if len(cat_cols) > 0 else [n]
            if any(v < 10 for v in per_group):
                issues.append({
                    "severity": "critical",
                    "issue": f"Bar chart on groups with n < 10. Hides distribution.",
                    "fix": f"Use raincloud or box_violin_beeswarm instead. Show individual points.",
                })
                break
    
    # Check for paired structure
    if "subject" in data.columns or "patient" in data.columns or "subject_id" in data.columns:
        if plot_type in ("bar", "barplot", "boxplot"):
            issues.append({
                "severity": "major",
                "issue": "Paired data detected but plot type doesn't show pairing.",
                "fix": "Use paired_dot, slopegraph, or raincloud with paired=True.",
            })
    
    # Check for fold/seed columns
    if any("fold" in c.lower() or "seed" in c.lower() for c in data.columns):
        issues.append({
            "severity": "critical",
            "issue": "Fold/seed columns detected. DO NOT treat them as independent replicates.",
            "fix": "Aggregate within dataset first, then pair across conditions.",
        })
    
    # Check for time column
    if any("time" in c.lower() or "day" in c.lower() or "week" in c.lower() for c in data.columns):
        if plot_type in ("bar", "barplot"):
            issues.append({
                "severity": "major",
                "issue": "Time series data plotted as bar chart. Loses trajectory information.",
                "fix": "Use line plot with error ribbon or slopegraph.",
            })
    
    # Check for many groups
    for col in cat_cols:
        if data[col].nunique() > 12:
            issues.append({
                "severity": "minor",
                "issue": f"'{col}' has {data[col].nunique()} unique values. "
                    f"This many categories may be hard to distinguish.",
                "fix": "Consider grouping, faceting, or a different colour palette.",
            })
    
    return issues


def find_problem(question: str) -> BioProblem | None:
    """Find the best-matching biological problem template from a natural language question."""
    q = question.lower()
    best_match = None
    best_score = 0
    
    for bp in BIO_PROBLEMS:
        score = 0
        keywords = bp.biological_question.lower() + " " + bp.problem_statement.lower()
        for word in q.split():
            if word in keywords:
                score += 1
        # Bonus for key terms
        for term in ["synerg", "combin", "drug", "dose", "representation", "featuriz",
                     "embedding", "surviv", "biomarker", "pathway", "mechanism",
                     "different", "express", "gene", "protein", "calibrat", "predict",
                     "cluster", "separat", "embed"]:
            if term in q and term in keywords:
                score += 2
        if score > best_score:
            best_score = score
            best_match = bp
    
    return best_match


def find_data_pattern(data: pd.DataFrame) -> DataToPlot | None:
    """Match a dataset to the best plot pattern."""
    n_rows, n_cols = data.shape
    n_num = len(data.select_dtypes(include=[np.number]).columns)
    n_cat = len(data.select_dtypes(exclude=[np.number]).columns)
    
    has_time = any(c in str(data.columns).lower() for c in ["time", "day", "week", "epoch"])
    has_subject = any(c in str(data.columns).lower() for c in ["subject", "patient", "id"])
    has_fold = any("fold" in c.lower() for c in data.columns)
    
    patterns = DATA_PATTERNS
    
    # Rank patterns by data fit
    best_pattern = None
    best_score = -1
    for pat in patterns:
        score = 0
        shape_desc = pat.data_shape.lower()
        if "continuous" in shape_desc and "categorical" in shape_desc and n_num >= 1 and n_cat >= 1:
            score += 3
        if "2 group" in shape_desc and n_cat >= 1 and data.iloc[:,0].nunique() >= 2:
            score += 2
        if "3+ group" in shape_desc and n_cat >= 1 and data.iloc[:,0].nunique() >= 3:
            score += 2
        if "paired" in shape_desc and has_subject:
            score += 3
        if "time" in shape_desc and has_time:
            score += 3
        if "embedding" in shape_desc and n_cols > 10:
            score += 2
        if "model" in shape_desc and "dataset" in shape_desc:
            if any("model" in c.lower() for c in data.columns) and any("dataset" in c.lower() for c in data.columns):
                score += 5
        if "fold" in shape_desc and has_fold:
            score += 2
        
        if score > best_score:
            best_score = score
            best_pattern = pat
    
    return best_pattern


def plot_decision_tree() -> dict:
    """Return the complete decision tree as a structured dictionary."""
    return {
        "question_categories": [
            {
                "category": "Group comparison",
                "sub_questions": ["2 groups, independent", "2 groups, paired", "3+ groups"],
                "data_needed": "continuous outcome + categorical group",
                "recommended": ["raincloud", "box_violin_beeswarm", "paired_dot"],
                "stats": ["Mann-Whitney U", "Wilcoxon signed-rank", "Kruskal-Wallis"],
            },
            {
                "category": "Correlation/Association",
                "sub_questions": ["Two variables", "Many variables", "Representation similarity"],
                "data_needed": "continuous variables",
                "recommended": ["scatter_regression", "pair_matrix", "split_heatmap"],
                "stats": ["Spearman/Pearson", "FDR correction", "CKA / mutual info"],
            },
            {
                "category": "Benchmarking/Model comparison",
                "sub_questions": ["2 models", "3+ models", "Many datasets"],
                "data_needed": "performance metric + model + dataset (+ fold + seed)",
                "recommended": ["critical_difference", "win_tie_loss", "dumbbell"],
                "stats": ["Wilcoxon signed-rank", "Friedman + Nemenyi", "FDR correction"],
                "critical_warning": "Aggregate within dataset. Folds/seeds are NOT independent.",
            },
            {
                "category": "Distribution",
                "sub_questions": ["Single group", "Multiple groups", "Paired change"],
                "data_needed": "continuous variable (+ groups)",
                "recommended": ["raincloud", "ridgeline", "ecdf", "boxen"],
                "stats": ["Shapiro-Wilk", "KS test", "Levene's test"],
            },
            {
                "category": "Drug combination / Synergy",
                "sub_questions": ["Is combination synergistic?", "Dose dependence?", "Context dependence?"],
                "data_needed": "Drug A dose, Drug B dose, response, context",
                "recommended": ["synergy_landscape", "state_compass", "context_switch_atlas"],
                "stats": ["Excess-over-additivity bootstrap", "Mixed-effects model"],
            },
            {
                "category": "Mechanism / Causal reasoning",
                "sub_questions": ["How do two drugs converge?", "What pathways mediate synergy?"],
                "data_needed": "Signed KG, drug targets, pathways",
                "recommended": ["causal_convergence_map", "pathway_interaction_compass", "evidence_network"],
                "stats": ["Permutation test (shuffle targets)", "Network enrichment"],
            },
            {
                "category": "Dimensionality reduction",
                "sub_questions": ["Do samples cluster?", "What drives variance?"],
                "data_needed": "High-dimensional data + group labels",
                "recommended": ["embedding_scatter", "PCA", "UMAP"],
                "stats": ["PERMANOVA", "Silhouette score"],
                "critical_warning": "UMAP can create false clusters. Always check with PCA first.",
            },
            {
                "category": "Survival / Time-to-event",
                "sub_questions": ["Does biomarker predict outcome?", "Do groups differ in survival?"],
                "data_needed": "Time, event indicator, group/covariates",
                "recommended": ["kaplan_meier", "forest_plot"],
                "stats": ["Log-rank test", "Cox regression", "Schoenfeld residuals"],
            },
        ]
    }
