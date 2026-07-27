"""Built-in datasets for examples."""

import pandas as pd, numpy as np, os
from pathlib import Path

_DATA_DIR = Path(__file__).parent.parent / "data"
_DATA_DIR.mkdir(exist_ok=True)

_DATASETS = {
    "penguins": {
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv",
        "description": "Penguin body measurements (Palmer Archipelago). Columns: species, island, bill_length_mm, bill_depth_mm, flipper_length_mm, body_mass_g, sex.",
    },
    "tips": {
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv",
        "description": "Restaurant tipping data. Columns: total_bill, tip, sex, smoker, day, time, size.",
    },
    "iris": {
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv",
        "description": "Fisher's iris measurements. Columns: sepal_length, sepal_width, petal_length, petal_width, species.",
    },
    "flights": {
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/flights.csv",
        "description": "Monthly airline passenger numbers. Columns: year, month, passengers.",
    },
    "fmri": {
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/fmri.csv",
        "description": "fMRI brain activity data. Columns: subject, timepoint, event, region, signal.",
    },
}

def load_dataset(name):
    """Load a built-in example dataset.
    
    Parameters
    ----------
    name : str
        One of: penguins, tips, iris, flights, fmri.
    """
    if name not in _DATASETS:
        raise ValueError(f"Unknown dataset: {name}. Options: {list(_DATASETS.keys())}")
    info = _DATASETS[name]
    cache_path = _DATA_DIR / f"{name}.csv"
    if cache_path.exists():
        return pd.read_csv(cache_path)
    # Try to download
    try:
        import urllib.request
        urllib.request.urlretrieve(info["url"], cache_path)
        return pd.read_csv(cache_path)
    except:
        # Fallback: generate synthetic data
        rng = np.random.default_rng(42)
        n = 200
        if name == "penguins":
            return pd.DataFrame({
                "species": np.repeat(["Adelie","Chinstrap","Gentoo"], 50),
                "bill_length_mm": rng.normal(40, 5, 150),
                "bill_depth_mm": rng.normal(17, 2, 150),
                "flipper_length_mm": rng.normal(200, 15, 150),
                "body_mass_g": rng.normal(4000, 500, 150),
                "sex": np.tile(["Male","Female"], 75)[:150],
                "island": np.repeat(["Torgersen","Biscoe","Dream"], 50),
            })
        elif name == "tips":
            return pd.DataFrame({
                "total_bill": rng.gamma(5, 2, n),
                "tip": rng.gamma(2, 0.5, n),
                "sex": rng.choice(["Male","Female"], n),
                "smoker": rng.choice(["Yes","No"], n),
                "day": rng.choice(["Thur","Fri","Sat","Sun"], n),
                "time": rng.choice(["Lunch","Dinner"], n),
                "size": rng.poisson(2, n) + 1,
            })
        elif name == "iris":
            return pd.DataFrame({
                "sepal_length": rng.normal(5.8, 0.8, 150),
                "sepal_width": rng.normal(3.0, 0.4, 150),
                "petal_length": rng.normal(3.8, 1.7, 150),
                "petal_width": rng.normal(1.2, 0.7, 150),
                "species": np.repeat(["setosa","versicolor","virginica"], 50),
            })
        elif name == "flights":
            return pd.DataFrame({
                "year": np.repeat(range(1949, 1961), 12),
                "month": np.tile(["Jan","Feb","Mar","Apr","May","Jun",
                                  "Jul","Aug","Sep","Oct","Nov","Dec"], 12),
                "passengers": rng.poisson(300, 144),
            })
        else:
            return pd.DataFrame({"x": rng.normal(0,1,100), "y": rng.normal(0,1,100),
                                 "group": rng.choice(["A","B"], 100)})

def list_datasets():
    """List available built-in datasets."""
    return {k: v["description"] for k, v in _DATASETS.items()}
