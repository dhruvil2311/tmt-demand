#!/usr/bin/env bash
set -euo pipefail
python -m tmt_mlops.data.generate
python -m tmt_mlops.pipeline.ingest
python -m tmt_mlops.pipeline.validate
python -m tmt_mlops.pipeline.transform
python -m tmt_mlops.model.train
python -m tmt_mlops.model.evaluate
python -m tmt_mlops.model.register
