# Recovery Runbook — SWYNEX Cloud Computing Internship Task 4

Project:Demo web deployment (simulated)  
Task:Document recovery procedure  
Prepared by: Sakshi Bhaikatti  
Environment: Local sandbox only; no real accounts or production systems

## 1. Purpose and scope
This runbook documents a reproducible backup, rollback, and recovery workflow for the supplied fictional practice dataset. It does not claim to recover a live web service or cloud infrastructure.

## 2. Supplied inputs and data fields
- `practice-data.csv` — supplied original practice input (24 records, 5 fields).
- `mock-input.json` — supplied mock input (JSON representation of practice records).
- `data-dictionary.csv` — supplied field descriptions.
- `validation-template.csv` — supplied test-record template.

Field names are retained as provided: `component`, `environment`, `requests`, `storage_gb`, `unit_cost`. The dictionary labels these as fictional practice values; units/meaning beyond those labels are not asserted.

## 3. Assumptions and decisions
1. Dataset is synthetic and scoped to a simulated exercise.
2. Valid component values are the observed set: `compute`, `storage`, `network`; valid environment values are the observed set: `local`, `preview`.
3. Numeric fields must be numeric and non-negative for this validation exercise. This constraint is an explicitly documented test decision, not a cloud-provider billing rule.
4. Missing values are rejected rather than silently imputed.
5. Backup is a file-level copy of the validated source; recovery writes a separate recovered output; rollback restores the working output from the backup.
6. Since no previous task artifact was supplied in this upload, this baseline is reconstructed from the supplied practice input as directed by the Learning Guide.
7. Backup is stored locally in the project folder. This is demonstrative only and is not geographically or account-isolated.

## 4. Recovery workflow
1. Keep the original `practice-data.csv` unchanged.
2. Validate schema and constraints.
3. Create a backup snapshot at `backup/practice-data-backup.csv`.
4. Produce `working-output.csv` as the working copy.
5. If working output is damaged, run rollback to restore it from the validated backup.
6. For recovery demonstration, restore backup to `recovered-output.csv`.
7. Compare restored content against the original and record outcomes in `validation-results.csv` and `evidence/execution-log.txt`.

## 5. Commands
Prerequisite: Python 3 and pandas installed.

From this folder:
```bash
python recovery_demo.py demo
python recovery_demo.py backup
python recovery_demo.py recover
python recovery_demo.py rollback
```
`demo` executes all validations, backup, recovery, and rollback demonstration. The other commands run an individual operation.

## 6. Tests and evidence
- T01 Normal input: expect 24 records to validate and working output to be written.
- T02 Empty input: expect a safe rejection with a clear message; no silent filling.
- T03 Constraint violation: expect negative `requests` to be rejected.
- T04 Backup and recovery: expect restored data to match original.
- T05 Rollback: expect deliberately altered working output to be restored to original state.

See `validation-results.csv` and `evidence/execution-log.txt`.

## 7. Limitations
- This is a local file-level simulation, not an actual web-server, database, cloud deployment, or infrastructure recovery.
- No RTO/RPO, backup retention, encryption, access-control, offsite backup, monitoring, or provider-specific settings are configured or tested.
- The practice values are fictional; `unit_cost` is preserved but not recalculated.
- Validation tests only the documented schema/value constraints and exact file restore behavior.
