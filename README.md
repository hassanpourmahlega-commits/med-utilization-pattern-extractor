# Med Utilization Pattern Extractor
This Python tool identifies medication additions, removals and switches over time from patient medication orders. It defines treatment outcomes based on medication change, assigned to follow-up windows relative to each patient's index date.
## Repository structure
```
med-utilization-pattern-extractor/
├── README.md
├── requirements.txt
├── config.py                        # settings: column names, follow-up, file paths
├── medication_outcome_extraction.py # main script
└── src/
   ├── __init__.py
   └── outcome_extractor.py         # follow-up windows and outcome functions
```
## Requirements
- Python 3.9 or later
- pandas
- numpy
```
pip install -r requirements.txt
```
## Input files
Set the file paths and column names in `config.py`.
| Setting | Contents |
|---|---|
| `medication_data` | Medication orders: patient ID, order date, medication description |
| `ID_file` | Patient IDs and index dates |
| `grouping_file` | Optional. Medication class mapping. Leave as `None` if not available |
| Column setting | Meaning |
|---|---|
| `PatientID` | Patient identifier column |
| `IndexDate` | Index date column |
| `OrderDate` | Medication order date column |
| `medication_description` | Medication name or description column |
### Grouping file (optional)
If provided, the grouping file must contain these columns:
| Column | Meaning |
|---|---|
| `med_name_base` | Medication name (first word of the order description) |
| `Group` | Drug class |
| `Acute or Preventive` | Value is acute, preventive or both |
## Follow-up settings
| Setting | Meaning |
|---|---|
| `start_month` | First follow-up month |
| `window_days` | Upper limit of the follow-up range, in days |
| `step_months` | Months between follow-ups |
Follow-up windows are capped at 5 years (1825 days) after the index date.
## Usage
1. Open `config.py` and set `data_dir`, the file names and the column names to match your data. Modify follow-up settings as desired.
2. Run from the repository folder:
```
python medication_outcome_extraction.py
```
Results are written to the path set in `out_put_file`.
## Output
For each patient and follow-up window, the tool reports medications added and removed compared with the previous order date, and a medication-change outcome (responder if no medication was added).
## Limitations
- Medications are identified by the first word of the description, so products sharing a first word (such as different insulins) are treated as the same medication.
- Changes are based on the set of medications ordered on each date. A drug not reordered on that date appears as removed, even if the patient is still taking it.
## Data privacy
No patient data is included in this repository. Do not commit patient-level data, identifiers or real file paths.
## Citation
If you use this tool, please cite this repository:
> Hassanpour MS. *Med Utilization Pattern Extractor*. GitHub, 2026. https://github.com/hassanpourmahlega-commits/med-utilization-pattern-extractor