# Day 16 — P3 training pipeline with MLflow

> [Day 16 plan](../../../daily-plan/day-16.md) · [Project](../README.md)

### Lab steps

1. Use a public tabular dataset (for example the scikit-learn diabetes data, saved as CSV). Register it as a data asset:
   `az ml data create --name diabetes-data --version 1 --type uri_file --path data/diabetes.csv`.
2. Write the components in `components/`:
   - `prep.yml` + `src/prep.py`: clean and split into train/test.
   - `train.yml` + `src/train.py`: train a model, `mlflow.autolog()`, log RMSE and R² on the test set.
   - `register.yml` + `src/register.py`: register the model **only if** R² ≥ a threshold.
3. Write `pipelines/train-pipeline.yml` that connects the 3 components on `cpu-cluster`.
4. Add `.github/workflows/train.yml`: on a push that changes `src/` or `components/`, sign in with OIDC and run `az ml job create -f pipelines/train-pipeline.yml --stream`.
5. Check in the studio: the pipeline graph, the MLflow metrics, and the registered model version.
