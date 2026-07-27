"""Example: Perturbation State Compass."""
import numpy as np, scianalyst as sa
rng = np.random.default_rng(42)
disease, healthy = np.array([0.,0.]), np.array([1.2,0.8])
drug_a, drug_b = np.array([0.5,0.1]), np.array([0.3,0.6])
combo = np.array([0.85,0.62])
sa.state_compass(disease, healthy, drug_a, drug_b, combo)
sa.save("figures/02_state_compass.svg")
print("Saved figures/02_state_compass.svg")
