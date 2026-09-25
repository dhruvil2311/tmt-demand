# Model Card — TMT Demand Forecast

## Model summary

A gradient-boosting regression pipeline predicts daily TMT demand in tons using product, region, price, inventory, order, weather and lagged demand signals.

## Intended use

- demand planning;
- procurement planning;
- sales capacity planning;
- inventory review.

## Not intended for

- direct autonomous purchase execution;
- financial credit decisions;
- safety-critical decisions;
- extrapolation far beyond the training population.

## Training data

The bundled dataset is synthetic. It is intended to demonstrate the system architecture and does not represent any actual customer, supplier or market dataset.

## Key assumptions

- historical lagged demand is available at scoring time;
- product and region values are known;
- price and inventory values are captured consistently;
- the future remains sufficiently similar to the historical operating regime.

## Known limitations

- synthetic data cannot establish real-world accuracy;
- weather is a weak proxy rather than a validated causal driver;
- a global regression model may underfit unusual SKU/region behavior;
- drift detection does not establish business impact by itself;
- no causal interpretation should be inferred from feature importance.

## Fairness / bias considerations

The demo does not contain protected-class data. Operational bias can still arise if certain regions or SKUs have sparse historical coverage. Production evaluation should therefore include segment-level sample counts and error metrics.

## Human oversight

Production model promotion should be reviewed by an ML/data owner before making high-impact operational decisions. The automated workflow is deliberately a trigger mechanism rather than a claim of fully autonomous governance.
