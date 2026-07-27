"""Example: Generate all plot types."""
import numpy as np, pandas as pd
import scianalyst as sa

rng = np.random.default_rng(42)
df = sa.load_dataset("penguins")
df2 = pd.DataFrame({"x": rng.normal(0,1,200), "y": rng.normal(0,1,200),
                    "group": rng.choice(["A","B","C"], 200)})

# Distribution
sa.raincloud(data=df, x="species", y="body_mass_g"); sa.save("figures/raincloud.svg"); plt.close()
sa.ecdf(data=df, x="body_mass_g", hue="species"); sa.save("figures/ecdf.svg"); plt.close()
sa.mirrored_density(rng.normal(10,2,100), rng.normal(12,2,80), labels=["Ctrl","Trt"]); sa.save("figures/mirrored_density.svg"); plt.close()

# Correlation
sa.scatter_regression(data=df2, x="x", y="y"); sa.save("figures/scatter.svg"); plt.close()
sa.split_heatmap(df2); sa.save("figures/split_heatmap.svg"); plt.close()

# Benchmarking
sa.critical_difference(np.array([1.5,2.1,3.8,4.2]), ["A","B","C","D"]); sa.save("figures/critical_difference.svg"); plt.close()

# Advanced
X = rng.normal(0,1,(200,2)); X[:100] += 1
sa.embedding_scatter(X, y=np.repeat([0,1],100)); sa.save("figures/embedding.svg"); plt.close()
print("All examples saved to figures/")
