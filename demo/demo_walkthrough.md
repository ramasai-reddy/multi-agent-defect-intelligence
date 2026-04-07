# Demo Walkthrough

This file helps you present the project clearly during interviews or in GitHub.

---

## Demo Goal

Show how a retail defect case moves through:

1. validation
2. enrichment
3. ML classification
4. severity scoring
5. retrieval
6. root-cause analysis
7. action recommendation
8. routing
9. report export

---

## Suggested Demo Sequence

### Step 1: Healthcheck
```bash
python run.py healthcheck
```
### Step 2: Validate data
```bash
python run.py validate-sample-data
```

### Step 3: Preprocess raw data
```bash
python run.py preprocess-data
python run.py preview-processed-data --rows 5
```
### Step 4: Train ML model
```bash
python run.py train-baseline
python run.py show-training-metrics
```
### Step 5: Build RAG index
```bash
python run.py build-rag-index
```

### Step 6: Inspect one sample case
```bash
python run.py inspect-classification --row-number 0
python run.py inspect-severity --row-number 0
python run.py inspect-retrieval --row-number 0
python run.py inspect-root-cause --row-number 0
```

### Step 7: Run full workflow
```bash
python run.py run-sample-case --row-number 0
```
### Step 8: Export reports
```bash
python run.py export-case-report --row-number 0
python run.py run-batch-cases --limit 5 --batch-name demo_batch
```
### Step 9: Record feedback and retrain
```bash
python run.py record-case-feedback --case-id DC-1001 --corrected-category packaging_defect --notes "Validated by analyst"
python run.py retrain-model
```
