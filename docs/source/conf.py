"""SciAnalyst documentation build configuration."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

project = "SciAnalyst"
copyright = "2026, SciAnalyst Team"
author = "SciAnalyst Team"
release = "0.2.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_gallery.gen_gallery",
    "sphinx_autodoc_typehints",
]

templates_path = ["_templates"]
exclude_patterns = []
html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]
html_css_files = ["css/custom.css"]
html_logo = "_static/logo.svg"
html_favicon = "_static/favicon.png"

html_theme_options = {
    "logo": {"text": "SciAnalyst", "image_light": "_static/logo.svg", "image_dark": "_static/logo.svg"},
    "github_url": "https://github.com/SaveenaSolanki/SciAnalyst",
    "twitter_url": "https://twitter.com",
    "icon_links": [
        {"name": "PyPI", "url": "https://pypi.org/project/scianalyst/", "icon": "fa-brands fa-python"},
    ],
    "use_edit_page_button": True,
    "show_toc_level": 2,
    "navbar_align": "left",
    "footer_start": ["copyright"],
    "footer_center": ["sphinx-version"],
}

# Sphinx Gallery config
sphinx_gallery_conf = {
    "examples_dirs": "../../examples",
    "gallery_dirs": "gallery",
    "filename_pattern": "/*.py",
    "ignore_pattern": "__init__",
    "capture_repr": ("_repr_html_", "__repr__"),
    "show_memory": True,
}

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable", None),
    "matplotlib": ("https://matplotlib.org/stable", None),
    "pandas": ("https://pandas.pydata.org/docs", None),
    "seaborn": ("https://seaborn.pydata.org", None),
}

napoleon_google_docstring = True
napoleon_numpy_docstring = True
autodoc_typehints = "description"
