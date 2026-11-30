"""Local integration-test runner for the Kerala monsoon project.

Runs the team's existing modules in a temporary project directory. This is a
working reference, not the course's final import-based integration driver.
Module entry points and actual data still require verification on the repo.
"""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CLEAN = 'clean_kerala_monsoon.csv'
AUDIT = 'monsoon_ingestion_audit.log'
FIGURES = ("primary_envelope.png", "monthly_rainfall_heatmap.png", "distribution_regimes.png")
DASHBOARD = 'interactive_dashboard.html'
STAGES = (
    ('Q1–Q2: ingestion', 'src.ingestion.ingestion'),
    ('Q3 and Pandas analysis: Q7–Q9', 'src.analysis.analyzer'),
    ('Q4–Q6: NumPy analysis', 'src.analyzer'),
    ('Q10–Q12: visualization', 'src.visualization.visualizer'),
)


def arguments():
    parser = argparse.ArgumentParser(description='Run and check the existing Kerala monsoon project modules')
    parser.add_argument('--input', type=Path, default=ROOT / 'data/raw/Kerala-Rainfall-Historical.csv')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'data/processed')
    parser.add_argument('--report-dir', type=Path, default=ROOT / 'reports')
    return parser.parse_args()


def count_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.reader(file)
        if next(reader, None) is None:
            raise ValueError(f'Empty CSV: {path.name}')
        return sum(1 for row in reader if any(cell.strip() for cell in row))


def require_file(path):
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f'Missing or empty generated artifact: {path.name}')


def run_module(workspace, label, module, env):
    print(f'\n--- {label} ({module}) ---', flush=True)
    result = subprocess.run([sys.executable, '-m', module], cwd=workspace,
                            env=env, timeout=180)
    if result.returncode != 0:
        raise RuntimeError(f'{module} exited with code {result.returncode}')


def main():
    args = arguments()
    try:
        raw = args.input.resolve()
        output = args.output_dir.resolve()
        reports = args.report_dir.resolve()
        require_file(raw)
        for _, module in STAGES:
            require_file(ROOT.joinpath(*module.split('.')).with_suffix('.py'))
        # Fresh outputs: never mistake earlier committed plots for a new run.
        with tempfile.TemporaryDirectory(prefix='kerala-pipeline-') as directory:
            workspace = Path(directory)
            shutil.copytree(ROOT / 'src', workspace / 'src',
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            raw_dir = workspace / 'data/raw'
            processed = workspace / 'data/processed'
            report_dir = workspace / 'reports'
            raw_dir.mkdir(parents=True)
            processed.mkdir(parents=True)
            (report_dir / 'figures').mkdir(parents=True)
            staged_raw = raw_dir / 'Kerala-Rainfall-Historical.csv'
            shutil.copy2(raw, staged_raw)
            env = os.environ.copy()
            env['MPLBACKEND'] = 'Agg'
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONPATH'] = str(workspace)
            run_module(workspace, *STAGES[0], env)
            clean, audit = processed / CLEAN, processed / AUDIT
            require_file(clean)
            require_file(audit)
            total, valid = count_csv(staged_raw), count_csv(clean)
            if not 0 < valid <= total:
                raise ValueError('Unexpected clean record count')
            print(f'Total: {total} | Valid: {valid} | Rejected: {total - valid}', flush=True)
            for label, module in STAGES[1:]:
                run_module(workspace, label, module, env)
            artifacts = [(clean, output / CLEAN), (audit, output / AUDIT)]
            artifacts.extend((report_dir / 'figures' / name, reports / 'figures' / name)
                             for name in FIGURES)
            artifacts.append((report_dir / DASHBOARD, reports / DASHBOARD))
            for source, destination in artifacts:
                require_file(source)
                if destination.resolve() == raw:
                    raise ValueError('Output would overwrite the input file')
            for source, destination in artifacts:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
                print(f'Saved: {destination}')
        print('\nAll module entry points exited successfully and required files were generated.')
        print('This does not prove that every Q1–Q12 calculation is correct.')
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f'Pipeline failed: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
