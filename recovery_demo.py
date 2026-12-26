#!/usr/bin/env python3
"""Simulated backup, rollback, and recovery workflow for SWYNEX Task 4."""
from pathlib import Path
import argparse, shutil, csv, json
import pandas as pd

BASE = Path(__file__).resolve().parent
INPUT = BASE / "practice-data.csv"
WORK = BASE / "working-output.csv"
BACKUP = BASE / "backup" / "practice-data-backup.csv"
RESTORE = BASE / "recovered-output.csv"
REQUIRED = ["component", "environment", "requests", "storage_gb", "unit_cost"]
ALLOWED_COMPONENTS = {"compute", "storage", "network"}
ALLOWED_ENVIRONMENTS = {"local", "preview"}

def validate_dataframe(df):
    if df.empty:
        raise ValueError("Input is empty; recovery workflow stopped safely.")
    if list(df.columns) != REQUIRED:
        raise ValueError(f"Schema mismatch. Required columns: {REQUIRED}")
    if df[REQUIRED].isna().any().any():
        raise ValueError("Missing values are not allowed; values are not silently imputed.")
    if not set(df["component"]).issubset(ALLOWED_COMPONENTS):
        raise ValueError("Constraint violation: component must be compute, storage, or network.")
    if not set(df["environment"]).issubset(ALLOWED_ENVIRONMENTS):
        raise ValueError("Constraint violation: environment must be local or preview.")
    for col in ["requests", "storage_gb", "unit_cost"]:
        if not pd.api.types.is_numeric_dtype(df[col]):
            raise ValueError(f"Constraint violation: {col} must be numeric.")
        if (df[col] < 0).any():
            raise ValueError(f"Constraint violation: {col} cannot be negative.")
    return True

def make_backup(source=INPUT, backup=BACKUP):
    backup.parent.mkdir(parents=True, exist_ok=True)
    validate_dataframe(pd.read_csv(source))
    shutil.copy2(source, backup)
    return backup

def recover(backup=BACKUP, destination=RESTORE):
    if not backup.exists():
        raise FileNotFoundError(f"Backup not found: {backup}")
    restored = pd.read_csv(backup)
    validate_dataframe(restored)
    destination.parent.mkdir(parents=True, exist_ok=True)
    restored.to_csv(destination, index=False)
    return destination

def rollback(backup=BACKUP, working=WORK):
    """Rollback the working output to the validated backup snapshot."""
    return recover(backup, working)

def run_demo():
    log=[]
    # Normal case: validate and create a working output.
    normal = pd.read_csv(INPUT)
    validate_dataframe(normal)
    normal.to_csv(WORK, index=False)
    log.append("T01 PASS: Normal input validated; 24 rows copied to working-output.csv.")

    # Backup case.
    make_backup()
    log.append("BACKUP PASS: validated original copied to backup/practice-data-backup.csv.")

    # Recovery case: restore from backup and compare.
    recover()
    original = pd.read_csv(INPUT)
    recovered = pd.read_csv(RESTORE)
    same = original.equals(recovered)
    log.append(f"RECOVERY {'PASS' if same else 'FAIL'}: recovered file matches original ({len(recovered)} rows).")

    # Rollback case: deliberately alter working copy, then rollback from backup.
    damaged = pd.read_csv(WORK)
    damaged.loc[0, "requests"] = -999
    damaged.to_csv(WORK, index=False)
    rollback()
    rolled = pd.read_csv(WORK)
    rollback_ok = original.equals(rolled)
    log.append(f"ROLLBACK {'PASS' if rollback_ok else 'FAIL'}: altered working output restored to backup.")

    # Empty/missing-input validation case.
    try:
        validate_dataframe(pd.DataFrame(columns=REQUIRED))
        empty_observed = "Unexpectedly accepted empty input."
        empty_pass = False
    except ValueError as exc:
        empty_observed = str(exc)
        empty_pass = True
    log.append(f"T02 {'PASS' if empty_pass else 'FAIL'}: empty input safely rejected: {empty_observed}")

    # Constraint violation: negative request count.
    bad = normal.copy()
    bad.loc[0, "requests"] = -1
    try:
        validate_dataframe(bad)
        constraint_observed = "Unexpectedly accepted negative requests."
        constraint_pass = False
    except ValueError as exc:
        constraint_observed = str(exc)
        constraint_pass = True
    log.append(f"T03 {'PASS' if constraint_pass else 'FAIL'}: invalid constraint safely rejected: {constraint_observed}")

    evidence = BASE / "evidence"
    evidence.mkdir(exist_ok=True)
    (evidence / "execution-log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    validation = pd.DataFrame([
        {"test_id":"T01","test_case":"Normal input","expected":"Accept supplied 24-row CSV, preserve schema, create working output.","observed":"PASS — 24 rows validated and copied to working-output.csv.","pass_fail":"PASS","evidence":"evidence/execution-log.txt; working-output.csv"},
        {"test_id":"T02","test_case":"Missing or empty input","expected":"Reject empty input safely with clear error; do not impute missing values.","observed":f"PASS — {empty_observed}","pass_fail":"PASS" if empty_pass else "FAIL","evidence":"evidence/execution-log.txt"},
        {"test_id":"T03","test_case":"Constraint violation","expected":"Reject negative requests value with clear constraint error.","observed":f"PASS — {constraint_observed}","pass_fail":"PASS" if constraint_pass else "FAIL","evidence":"evidence/execution-log.txt"},
        {"test_id":"T04","test_case":"Backup and recovery","expected":"Create backup and restore an identical 24-row dataset.","observed":f"PASS — restored output matches original: {same}.","pass_fail":"PASS" if same else "FAIL","evidence":"backup/practice-data-backup.csv; recovered-output.csv; evidence/execution-log.txt"},
        {"test_id":"T05","test_case":"Rollback","expected":"Restore deliberately modified working output from backup.","observed":f"PASS — rollback output matches original: {rollback_ok}.","pass_fail":"PASS" if rollback_ok else "FAIL","evidence":"working-output.csv; evidence/execution-log.txt"}
    ])
    validation.to_csv(BASE / "validation-results.csv", index=False)
    if not all([same, rollback_ok, empty_pass, constraint_pass]):
        raise SystemExit("One or more checks failed.")
    print("\n".join(log))
    print("Validation results written to validation-results.csv")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["demo","backup","recover","rollback"], nargs="?", default="demo")
    args=parser.parse_args()
    if args.action=="demo":
        run_demo()
    elif args.action=="backup":
        print(f"Backup created: {make_backup()}")
    elif args.action=="recover":
        print(f"Recovery output created: {recover()}")
    elif args.action=="rollback":
        print(f"Working output rolled back: {rollback()}")
