PYTHON ?= python
TOLERANCE ?= 0.03
FEATURE_SET ?= cheap

.PHONY: setup build run all test clean

setup:
	$(PYTHON) -m pip install -r requirements.txt

build:
	$(PYTHON) scripts/01_build_candidate_scores.py

run:
	$(PYTHON) scripts/02_run_routers.py --tolerance $(TOLERANCE) --feature-set $(FEATURE_SET)

all: build run

test:
	$(PYTHON) -m pytest

clean:
	rm -f data/processed/*.parquet data/outputs/*.parquet reports/*.csv reports/*.md reports/*.json
