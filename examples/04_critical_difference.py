"""Example: Critical difference diagram."""
import numpy as np, scianalyst as sa
ranks = np.array([1.5, 2.1, 3.8, 4.2, 5.0])
labels = ["CDI", "GROVER", "ChemBERTa", "Mordred", "Signaturizer"]
sa.critical_difference(ranks, labels)
sa.save("figures/04_critical_difference.svg")
print("Saved figures/04_critical_difference.svg")
