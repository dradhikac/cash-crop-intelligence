# Model Artifacts

## Purpose
This directory stores trained models, preprocessing pipelines, prediction-interval calibration artifacts, training manifests, checksums, and local model registry metadata.

## Permitted Contents
- Locally generated model binaries (e.g., XGBoost JSON/UBJSON, trusted scikit-learn Joblib artifacts), calibration objects, and registry manifests.

## Restrictions
- Generated model artifacts must not be committed to Git (ignored by `.gitignore`).
- Untrusted serialized model artifacts (such as Joblib or pickle files from unverified sources) must never be loaded.
