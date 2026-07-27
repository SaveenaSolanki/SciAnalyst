"""
Perturbation State Compass — SynMol signature plot.

Shows disease → drug A → drug B → combination state → healthy target
in latent space geometry.
"""
import numpy as np
import scianalist as sa

state = {
    "disease": np.array([0.0, 0.0]),
    "healthy": np.array([1.5, 0.6]),
    "drug_a": np.array([0.6, 0.1]),
    "drug_b": np.array([0.4, 0.7]),
    "combo_pred": np.array([1.1, 0.5]),
}
sa.figure(89, 80)
sa.state_compass(state["disease"], state["healthy"], state["drug_a"], state["drug_b"], state["combo_pred"])
sa.save("figures/state_compass.svg")
