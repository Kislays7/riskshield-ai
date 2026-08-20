// Copied from ml/artifacts/evaluation_metrics.json after the latest local training run.
// Kept frontend-local so the static dashboard does not need a new API contract.
export const modelMetrics = {
  modelName: "Logistic Regression",
  trainSamples: 8000,
  testSamples: 2000,
  fraudPercentage: 6.24,
  threshold: 0.7,
  precision: 0.2893401015228426,
  recall: 0.456,
  f1: 0.35403726708074534,
  rocAuc: 0.7984768000000001,
  prAuc: 0.3244856882717489,
  confusionMatrix: [[1461, 414], [36, 89]],
} as const;
