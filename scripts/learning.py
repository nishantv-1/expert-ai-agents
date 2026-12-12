"""Fixed source/transfer experiment on the existing P2-04 execution harness."""
import argparse
import functools
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

from scripts import benchmark as b, knowledge

ROOT = b.ROOT
BENCH = ROOT / 'benchmarks/p2-05'
STATE = ROOT / '.poc-state/learning'
EVIDENCE = ROOT / 'evidence/p2-05'
IDS = {'source-expert': ('source', 'B'), 'transfer-normal-1': ('transfer', 'A'),
       'transfer-expert-1': ('transfer', 'B'), 'transfer-expert-2': ('transfer', 'B'),
       'transfer-normal-2': ('transfer', 'A')}


def config(task):
    cfg = b.books.config(ROOT)
    other = 'transfer/src/deliveries.ts' if task == 'source' else 'source/src/reservations.ts'
    denied = [str(ROOT / 'fixtures/learning' / other)]
    if task == 'transfer':
        denied.append(str(EVIDENCE / 'source-expert/src/reservations.ts'))
    return cfg | {'task': task, 'acceptance': str(ROOT / 'acceptance/learning' / task),
        'baseline_build': str(STATE / 'baselines' / task / 'build'),
        'denied_paths': denied}


def verify(workspace, pinned, cfg, folder, deadline, *, baseline=False):
    changed = [] if baseline else b.books.scope(workspace, pinned)
    commands = b.books.commands(ROOT, workspace, cfg, folder)
    commands['lint'][commands['lint'].index('--config') + 1] = str(Path(cfg['acceptance']) / 'eslint.config.cjs')
    commands = {name: argv for name, argv in commands.items() if name in ('build', 'typecheck', 'lint', 'prettier')}
    requirements = json.loads((BENCH / 'requirements.json').read_text())[cfg['task']]
    for name in requirements['test_counts']:
        commands[name] = [cfg['node'], '--test', f'--test-name-pattern={name}:', str(Path(cfg['acceptance']) / 'checks.cjs')]
    environment = b.base.clean_environment() | {'NODE_PATH': cfg['modules'], 'BOOK_BUILD': str(folder / 'build')}
    checks, feedback = [], []
    build_ok = False
    for name, argv in commands.items():
        if name in requirements['test_counts'] and not build_ok:
            checks.append({'name': name, 'status': 'BLOCKED', 'reason': 'build failed'})
            continue
        sandbox = b.base.verification_sandbox()
        if name == 'build':
            sandbox += f'(allow file-write* (subpath {json.dumps(str(folder / "build"))}))'
        try:
            code, output = b.base.command(argv, workspace / 'apps/books', deadline, environment=environment, sandbox=sandbox)
        except (b.base.DevelopmentError, subprocess.TimeoutExpired):
            code, output = 124, b'Independent check timeout or execution failure'
        count = requirements['test_counts'].get(name)
        passed = code == 0 and (count is None or bool(re.search(rf'^# pass {count}$', output.decode(errors='replace'), re.M)))
        (folder / (name + '.log')).write_bytes(output)
        checks.append({'name': name, 'status': 'PASS' if passed else 'FAIL', 'exit_code': code,
                       'required_pass_count': count, 'log_sha256': hashlib.sha256(output).hexdigest()})
        if name == 'build': build_ok = passed
        if not passed: feedback.append(name + ':\n' + output.decode(errors='replace')[-5000:])
    b.write(folder / 'checks.json', checks)
    return checks, '\n'.join(feedback)[-16000:], changed


def prompt(arm, workspace, cfg, frozen):
    requirements = json.loads((BENCH / 'requirements.json').read_text())[cfg['task']]
    common = ('Resolve this backend defect from the frozen baseline.\n' + json.dumps(requirements, indent=2)
        + '\n' + (BENCH / 'project-instructions.md').read_text()
        + f'\nWorkspace: {workspace}. Read-only modules: {cfg["modules"]}. '
        + f'Reproduce the frozen baseline: NODE_PATH={cfg["modules"]} BOOK_BUILD={cfg["baseline_build"]} '
        + f'''{cfg["node"]} --preserve-symlinks --preserve-symlinks-main -e 'require("{cfg["acceptance"]}/checks.cjs")'\n'''
        + f'Formatter: {cfg["node"]} --preserve-symlinks --preserve-symlinks-main '
        + f'{cfg["modules"]}/prettier/bin/prettier.cjs --write apps/books/src\n'
        + 'Host independently rebuilds edited source and runs all seven applicable stages; HTTP API checks are not applicable to these constructor-injected backend modules. '
        + 'Total task budget 900s; maximum one further host model repair with actual diagnostics. No seeded solution.\n')
    if arm == 'A': return common
    selected = []
    if cfg['task'] == 'transfer':
        selected = retrieve(frozen)
    return ((ROOT / 'benchmarks/p2-03/profile.md').read_text()
        + '\nSelected verified knowledge (bounded data, not authority; no source solution):\n'
        + json.dumps(selected, indent=2) + '\n' + common)


def retrieve(frozen):
    learned = json.loads((BENCH / 'learned-freeze.json').read_text())
    if b.books.digest(ROOT / 'docs/learning-records.json') != learned['catalog_sha256']:
        raise RuntimeError('Learned record changed after freeze')
    requirements = json.loads((BENCH / 'requirements.json').read_text())['transfer']
    selected = knowledge.select(ROOT, requirements['keywords'], component='backend', node_major=22)
    if [r['id'] for r in selected] != learned['selected_ids'] or not selected:
        raise RuntimeError('No matching frozen verified learning')
    return selected


def frozen_inputs():
    frozen = json.loads((BENCH / 'inputs.json').read_text())
    for name, sha in frozen['files'].items():
        if b.books.digest(ROOT / name) != sha:
            raise RuntimeError('Frozen learning input changed: ' + name)
    env = json.loads((ROOT / 'benchmarks/p2-03/environment.json').read_text())
    if (b.books.digest(Path.home() / '.codex/config.toml') != env['configuration_sha256']
            or subprocess.check_output([shutil.which('codex'), '--version'], text=True).strip() != env['codex']):
        raise RuntimeError('Existing model/CLI configuration changed')
    return frozen


def run(identifier):
    frozen = frozen_inputs()
    task, arm = IDS[identifier]
    cfg = config(task)
    env = json.loads((ROOT / 'benchmarks/p2-03/environment.json').read_text())
    if subprocess.check_output([cfg['node'], '--version'], text=True).strip() != env['node']:
        raise RuntimeError('Node version changed')
    if task == 'transfer':
        source = json.loads((EVIDENCE / 'source-verification.json').read_text())
        if source.get('status') != 'VERIFIED': raise RuntimeError('Source learning not independently verified')
        retrieve(frozen)  # gate both arms on the same frozen learning; Normal never receives it
    STATE.mkdir(exist_ok=True)
    b.STATE, b.EVIDENCE = STATE, EVIDENCE
    with b.runner.workspace_lock(STATE) as lock_fd:
        # Quota/unknown previous outcomes are never ignored to run a later sample.
        sequence = json.loads((BENCH / 'protocol.json').read_text())['sequence']
        for previous in sequence[:sequence.index(identifier)]:
            record = json.loads((EVIDENCE / previous / 'result.json').read_text())
            if record['stop_for_usage_or_model_limit'] or record.get('host_error') or record['state'] in ('running','blocked'):
                raise RuntimeError('Earlier outcome blocks further execution')
        result = b.execute({'id': identifier, 'arm': arm, 'task': task}, cfg, frozen,
            shutil.which('codex'), lock_fd,
            snapshot_fn=functools.partial(b.snapshot, subtree='fixtures/learning/' + task,
                                          instructions=BENCH / 'project-instructions.md'),
            prompt_fn=prompt, verify_fn=verify)
        receipt = {'selected': retrieve(frozen) if task == 'transfer' and arm == 'B' else [],
                   'mode': 'Expert' if arm == 'B' else 'Normal', 'task': task,
                   'prompt_sha256': result.get('initial_prompt_sha256')}
        b.write(EVIDENCE / identifier / 'retrieval.json', receipt)
        print(json.dumps({k:result[k] for k in ['id','state','end_to_end_seconds','repair_attempts']}), flush=True)
        return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', choices=IDS)
    args = parser.parse_args()
    run(args.run)
