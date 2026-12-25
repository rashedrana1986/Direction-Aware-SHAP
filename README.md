# Direction-Aware SHAP

Code for the article on Direction-Aware SHAP decomposition in software defect prediction (contact: Md. Rashedul Islam, Department of CSE, IUBAT, Dhaka, Bangladesh; rashed@iubat.edu).

Standard global SHAP importance is the mean absolute SHAP value of a metric, which removes the sign of the contributions. Direction-Aware SHAP splits this value into a positive part and a negative part:

| Quantity | Definition |
|---|---|
| I⁺ | mean of max(φ, 0): contributions above the baseline |
| I⁻ | mean of max(−φ, 0): contributions below the baseline |
| Total importance | I⁺ + I⁻, equal to the mean absolute SHAP value |
| Direction Index D | (I⁺ − I⁻) / (I⁺ + I⁻ + ε), with ε = 10⁻⁸ |

A negative D means that the contributions of a metric are mostly below the model's baseline. It does **not** mean that the metric reduces defect risk or protects against defects.

## Contents

| Path | Description |
|---|---|
| `notebook/DirectionAwareSHAP_experiments.ipynb` | Runs all experiments on the eighteen datasets and writes every table and figure |
| `notebook/DirectionAwareSHAP_Extra50.ipynb` | Repeats the experiment on all fifty usable datasets of the collection and examines class balance |
| `notebook/DirectionAwareSHAP_Extra50_Details.ipynb` | Reads the saved results of the fifty datasets and writes detailed tables and the plots of each dataset |
| `scripts/get_data.py` | Downloads the datasets from a public copy and checks the SHA-256 checksum of every file |
| `scripts/supplement_statistics.py` | Computes further statistics of the supplement from the saved results |
| `results/main` | Result tables of the eighteen main datasets; `T01_dataset_versions.csv` holds the checksums |
| `results/extra50`, `results/extra50_details` | Result tables of the fifty datasets; `E01_datasets.csv` holds the checksums |
| `requirements.txt` | Package versions of the runs reported in the article (Python 3.13, Google Colab) |
| `LICENSE` | MIT licence |

## Experiments

| Part | What it does |
|---|---|
| A | Original stratified 75/25 split (seed 42), with the imputation median fitted on all data and on the training data only |
| B | Repeated stratified cross-validation: 5 folds, 10 seeds (42 to 51), 50 models per dataset |
| C | Precision, recall, F1, MCC, balanced accuracy, ROC-AUC and PR-AUC; Direction-Aware SHAP tables |
| D | Sensitivity of the behaviour labels to the threshold θ (0.05 to 0.30; 0.10 is used) |
| E | Relation between the Direction Index and class balance, with bootstrap confidence intervals |
| F | Figures |
| G | Consistency checks, settings, package versions and zip files |

Model: `RandomForestClassifier(n_estimators=300, class_weight="balanced")`, explained with `shap.TreeExplainer`. In Part B, missing values are replaced by the median of the training folds.

## Running the notebook

**Data.** Run `python scripts/get_data.py notebook/Dataset_xAI_Bug` to download the eighteen CSV files.

**Google Colab.** Put the eighteen CSV files in a Drive folder named `Dataset_xAI_Bug`, open the notebook, and choose *Runtime → Run all*. Finished work is saved, so an interrupted run continues where it stopped.

**Local computer.** Run `pip install -r requirements.txt jupyter`, place the folder `Dataset_xAI_Bug` beside the notebook (the command above does this), and run all cells.

The results are written to `xai_outputs_Revision`. The folder name can be changed with `OUT_DIR` in the settings cell.

**Fifty datasets.** Run the main notebook first. Then download all files with `python scripts/get_data.py --all notebook/Dataset_xAI_Bug_Usable50`, run `DirectionAwareSHAP_Extra50.ipynb` (several hours on Colab because of `prop-1` to `prop-5`; `RUN_LARGE = False` leaves them out), and then `DirectionAwareSHAP_Extra50_Details.ipynb`.

scikit-learn is fixed to version 1.8.0. Version 1.9 changed how class weights are used in Random Forest, and the results differ from those of versions 1.6 to 1.8.

## Data

The datasets were collected by Jureczko and Madeyski [1] and distributed through the PROMISE repository. `scripts/get_data.py` downloads them from the public copy in [klainfo/DefectData](https://github.com/klainfo/DefectData) (MIT licence), folder `inst/extdata/terapromise/ck`, at commit `e65993d`:

`ant-1.7`, `camel-1.0`, `camel-1.6`, `arc`, `ivy-2.0`, `prop-6`, `redaktor`, `jedit-3.2`, `jedit-4.2`, `log4j-1.1`, `lucene-2.0`, `poi-2.0`, `synapse-1.0`, `synapse-1.2`, `velocity-1.6`, `xalan-2.4`, `xerces-1.2`, `xerces-1.3`

The notebook expects the files of `arc`, `ivy-2.0`, `prop-6` and `redaktor` under the names `data_arc.csv`, `data_ivy-2.0.csv`, `data_prop-6.csv` and `data_redaktor.csv`; the script saves them under these names.

Each file has one row per class, twenty static code metrics and a `bug` column with the number of recorded bugs. The notebook stops if a file is missing or does not have twenty metrics, and it records the size and SHA-256 checksum of every file in `tables/T01_dataset_versions.csv`.

[1] M. Jureczko and L. Madeyski, "Towards identifying software project clusters with regard to defect prediction," in *Proc. 6th International Conference on Predictive Models in Software Engineering (PROMISE 2010)*, 2010. https://doi.org/10.1145/1868328.1868342

## Licence

The code is released under the MIT licence (see `LICENSE`).
