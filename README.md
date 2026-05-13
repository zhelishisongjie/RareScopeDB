<div align="center">
  <img src="./figures/RareScopeDB.jpg" alt="RareScopeDB" width="360">
</div>

<h1 align="center">Identifying Knowledge Blind Spots and Confident Hallucinations in Large Language Models for Rare Diseases with Perplexity and Disease Knowledge Score</h1>

<p align="center">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-green" alt="License"></a>
  <img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/data-9171%20diseases-orange" alt="Data">
</p>

---

## Overview

This repository provides the data and core analysis code for the study:

**"Identifying Knowledge Blind Spots and Confident Hallucinations in Large Language Models for Rare Diseases with Perplexity and Disease Knowledge Score"**

The study evaluates structured rare-disease knowledge in a large language model using 9,171 HPO rare disease-phenotype-gene associations. Model-generated phenotype and gene sets are compared with HPO reference knowledge, summarized with Disease Knowledge Score (DKS), and paired with output-token perplexity (PPL) to identify disease-level knowledge states:

- **Stable Knowledge**: low PPL, high DKS; adequate knowledge with high confidence.
- **Knowledge Blind Spot**: high PPL, low DKS; limited knowledge with high uncertainty.
- **Confident Hallucination**: low PPL, low DKS; limited knowledge with high confidence.
- **Unstable Knowledge**: high PPL, high DKS; adequate knowledge with high uncertainty.

An online browser for inspecting the released disease-level records is available at **https://bioinf.org.cn:8055/**.

## Repository Structure

```bash
.
|-- README.md
|-- requirements.txt
|-- figures/
|   `-- RareScopeDB.jpg
|-- data/
|   |-- RareScopeDB.xlsx
|   |-- qwen3.6-35b-a3b_raw.xlsx
|   `-- downstream_diagnosis_questions/
|       |-- FGDD_questions.xlsx
|       `-- Rarebench_questions.xlsx
`-- code/
    |-- metrics_utils.py
    |-- perplexity_pipeline.ipynb
    |-- results_analyze1.ipynb
    |-- Diagnosis.ipynb
    `-- HPO_Standardization_tools/
        |-- phenotype_tool.ipynb
        `-- HPO/
            |-- hp.obo
            |-- hp.json
            |-- HPO_data.jsonl
            `-- HPO_terms.csv
```

## Data Resources

- `data/RareScopeDB.xlsx`: released disease-level analysis table, including disease identifiers, disease names, reference phenotype/gene information, PPL percentile, DKS percentile, and PPL-DKS knowledge state.
- `data/qwen3.6-35b-a3b_raw.xlsx`: raw rare-disease prompts and model outputs used for the structured knowledge evaluation.
- `data/downstream_diagnosis_questions/FGDD_questions.xlsx`: FGDD downstream diagnosis questions used for diagnostic performance analysis.
- `data/downstream_diagnosis_questions/Rarebench_questions.xlsx`: RareBench downstream diagnosis questions used for diagnostic performance analysis; this workbook includes the HMS, LIRICAL, MME, and RAMEDIS subsets.

Identifiers are kept as originally stored in the released workbooks.

## Code

- `code/perplexity_pipeline.ipynb`: workflow for querying the model and collecting output-token log probabilities.
- `code/HPO_Standardization_tools/phenotype_tool.ipynb`: HPO standardization workflow for model-generated phenotype terms.
- `code/results_analyze1.ipynb`: phenotype/gene performance metrics, DKS, PPL-DKS knowledge-state assignment, and downstream diagnostic analysis workflow.
- `code/Diagnosis.ipynb`: downstream rare-disease diagnosis inference workflow.
- `code/metrics_utils.py`: shared functions used by the analysis notebook.

API keys and API base URLs in the notebooks are intentionally replaced with placeholders. Before running API-dependent cells, enter your own API key and endpoint where indicated.

## Requirements

```bash
pip install -r requirements.txt
```

The notebooks were prepared with Python 3.10+. Some workflows require external LLM APIs and may need user-specific API credentials.

## HPO Notice

The files under `code/HPO_Standardization_tools/HPO/` are derived from the Human Phenotype Ontology (HPO) resources and are included to support reproducibility of phenotype standardization. Please use these files in accordance with the original HPO license and citation requirements.

## Contact

For technical questions, please contact **Jie Song**: songjie02_09@163.com  

## Citation

Citation information will be updated after publication.
