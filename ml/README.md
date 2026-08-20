# ML risk engine

This package trains a development-only fraud-risk classifier on synthetic data. It is not trained on Razorpay data or any real financial data.

From the project root, run `python -m ml.src.generate_dataset` and `python -m ml.src.train`. Training compares Logistic Regression and Random Forest with stratified data splitting, prints precision/recall/F1/ROC-AUC/confusion matrices, and saves the selected pipeline plus metrics in `ml/artifacts/`.
