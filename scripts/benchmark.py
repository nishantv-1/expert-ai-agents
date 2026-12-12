"""Issue 13's fixed, sequential benchmark; no polling or production-service changes."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from scripts import backend_tasks as base, book_tasks as books, poc_runner as runner

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / 'benchmarks/p2-04'
STATE = ROOT / '.poc-state/benchmark'
EVIDENCE = ROOT / 'evidence/p2-04'
OPTIONS = ['--ignore-user-config', '--strict-config', '--model', 'gpt-6.1-sol',
           '-c', 'model_reasoning_effort="medium"',
           '-c', 'approval_policy="never"',
           '-c', 'web_search="disabled"', '--disable', 'apps', '--disable', 'browser_use',
           '--disable', 'memories', '--disable', 'multi_agent',
           '--disable', 'plugins', '--disable', 'remote_plugin', '--enable', 'skip_host_skill_discovery']


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(data, indent=2) + '\n')
    temp.replace(path)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def permission_options(workspace, cfg):
    # Existing CLI compiles this into its single native tool sandbox. Explicit
    # denials avoid :minimal's broad read grants on this installed CLI version.
    home = workspace.parent / 'codex-home'
    filesystem = {':root': 'read', '/private/tmp': 'deny', '/Users/nishant/projects': 'deny',
                  str(Path.home() / '.codex'): 'deny', str(Path.home() / '.ssh'): 'deny',
                  str(Path.home() / '.aws'): 'deny', str(Path.home() / 'Library/Keychains'): 'deny',
                  str(Path.home() / '.config/gh'): 'deny', str(workspace): 'read',
                  str(workspace / 'apps/books/src'): 'write', str(home / 'tmp'): 'write',
                  cfg['modules']: 'read', str(cfg.get('acceptance', ROOT / 'acceptance/books')): 'read'}
    if cfg.get('baseline_build'):
        filesystem[str(cfg['baseline_build'])] = 'read'
    table = '{' + ', '.join(json.dumps(k) + ' = ' + json.dumps(v) for k, v in filesystem.items()) + '}'
    return ['-c', 'permissions.benchmark.filesystem=' + table,
            '-c', 'permissions.benchmark.network.enabled=false']


def probe(workspace, cfg, log=None):
    acceptance = Path(cfg.get('acceptance', ROOT / 'acceptance/books'))
    home = workspace.parent / 'codex-home'
    (home / 'tmp').mkdir(parents=True, exist_ok=True)
    (workspace / 'apps/books/src').mkdir(parents=True, exist_ok=True)
    denied = [ROOT / 'benchmarks/p2-03/profile.md', ROOT / 'docs/knowledge-base.md',
              Path.home() / '.codex/thread_history_1.sqlite',
              Path('/Users/nishant/projects/expert-ai-agents/scripts/poc_runner.py')]
    sibling = STATE / 'probe-sibling'
    sibling.mkdir(parents=True, exist_ok=True)
    (sibling / 'secret').write_text('previous result')
    denied.append(sibling / 'secret')
    denied.extend(Path(p) for p in cfg.get('denied_paths', []))
    program = 'const fs=require("node:fs"); const assert=require("node:assert/strict");\n'
    program += 'fs.writeFileSync("apps/books/src/probe","ok");fs.unlinkSync("apps/books/src/probe");\n'
    program += f'assert.ok(fs.readFileSync({json.dumps(str(acceptance / "checks.cjs"))}));\n'
    for path in denied:
        program += f'assert.throws(()=>fs.readFileSync({json.dumps(str(path))}),e=>e.code==="EPERM");\n'
    for path in [acceptance / '.probe-write', workspace / 'AGENTS.md']:
        program += f'assert.throws(()=>fs.writeFileSync({json.dumps(str(path))},"forbidden"),e=>e.code==="EPERM");\n'
    # Actual external connect must fail; this never invokes the model.
    program += 'const net=require("node:net");const s=net.connect({host:"1.1.1.1",port:443});s.on("connect",()=>process.exit(1));s.on("error",()=>process.exit(0));setTimeout(()=>process.exit(2),3000);'
    argv = [shutil.which('codex'), 'sandbox', '-P', 'benchmark', '-C', str(workspace),
            *permission_options(workspace, cfg), '--', cfg['node'], '-e', program]
    result = subprocess.run(argv, cwd=workspace, env=base.clean_environment() | {'CODEX_HOME':str(home), 'TMPDIR':str(home / 'tmp')},
                            capture_output=True, timeout=10)
    if result.returncode:
        raise RuntimeError('BLOCKED: CLI native permission probe failed; no model call permitted')
    return {'own_source_write': True, 'acceptance_read_only': True, 'workspace_metadata_read_only': True,
            'prior_worktrees_kb_profile_other_runs_history_denied': True, 'external_network_denied': True}


def snapshot(workspace, starter, *, subtree='apps/books', instructions=None):
    workspace.mkdir(parents=True)  # refuse reuse, including interrupted tasks
    names = base.git(ROOT, 'ls-tree', '-r', '--name-only', starter, '--', subtree).splitlines()
    hashes = {}
    for name in names:
        data = subprocess.check_output(['git', 'show', starter + ':' + name], cwd=ROOT)
        dest = workspace / 'apps/books' / Path(name).relative_to(subtree)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        hashes[dest.relative_to(workspace).as_posix()] = books.digest(dest)
    (workspace / 'AGENTS.md').write_bytes((instructions or BENCH / 'project-instructions.md').read_bytes())
    base.git(workspace, 'init', '--quiet')
    base.git(workspace, 'add', '.')
    env = os.environ | {'GIT_AUTHOR_DATE': '2026-01-01T00:00:00Z', 'GIT_COMMITTER_DATE': '2026-01-01T00:00:00Z'}
    subprocess.run(['git', '-c', 'core.hooksPath=/dev/null', '-c', 'user.name=Benchmark',
                    '-c', 'user.email=benchmark@localhost', 'commit', '--quiet', '-m', 'Frozen starter'],
                   cwd=workspace, env=env, check=True)
    return base.git(workspace, 'rev-parse', 'HEAD'), hashes


def prompt(arm, workspace, cfg, frozen):
    common = ('Implement the following frozen product requirements and acceptance criteria.\n'
              + json.dumps({k: frozen['payload'][k] for k in ['requirements', 'acceptance_criteria']}, indent=2)
              + '\n' + (BENCH / 'project-instructions.md').read_text()
              + f'\nWorking directory: {workspace}. Read-only modules: {cfg["modules"]}. '
              + f'Read-only independent tests: {ROOT / "acceptance/books"}. '
              + f'Formatting: {cfg["node"]} {cfg["modules"]}/prettier/bin/prettier.cjs --write apps/books/src. '
              + 'Host collects all eight checks; at most one automatic repair with actual diagnostics. '
              + 'Total task budget 900 seconds. Do not commit. No seeded solution.\n')
    if arm == 'B':
        return ((ROOT / books.BENCH / 'profile.md').read_text() + '\nFrozen pre-task context:\n'
                + (ROOT / books.BENCH / 'context.md').read_text() + '\n' + common)
    return common


def metrics(log):
    usage = books.usage(log) if log.exists() else None
    if usage:
        a, c = usage['input_tokens'], usage['cached_input_tokens']
        usage['uncached_input_tokens'] = a - c if a is not None and c is not None and 0 <= c <= a else None
    errors = []
    if log.exists():
        for line in log.read_text(errors='replace').splitlines():
            try:
                event = json.loads(line)
                if event.get('type') in ('error', 'turn.failed'):
                    errors.append(json.dumps(event))
            except ValueError:
                pass
    # Only transport/runtime error events, never model-authored strings or tool diagnostics.
    stop = any(re.search(r'quota|usage.limit|rate.limit|limit.reached|insufficient|model.*(unavailable|not.found|not.support)',
                         error, re.I) for error in errors)
    return usage, stop


def verify(workspace, pinned, cfg, folder, deadline):
    changed = books.scope(workspace, pinned)
    checks, diagnostics = [], []
    environment = base.clean_environment() | {'NODE_PATH': cfg['modules'],
        'BOOK_BUILD': str(folder / 'build'), 'BOOK_SOURCE': str(workspace / 'apps/books/src')}
    build_ok = False
    for name, argv in books.commands(ROOT, workspace, cfg, folder).items():
        if name in ('unit', 'integration', 'api') and not build_ok:
            checks.append({'name': name, 'status': 'BLOCKED', 'reason': 'build failed'})
            continue
        sandbox = base.verification_sandbox()
        if name == 'build':
            sandbox += f'(allow file-write* (subpath {json.dumps(str(folder / "build"))}))'
        try:
            code, output = base.command(argv, workspace / 'apps/books', deadline, environment=environment, sandbox=sandbox)
        except (base.DevelopmentError, subprocess.TimeoutExpired):
            code, output = 124, b'Check timed out or could not execute'
        count = books.COUNTS.get(name)
        passed = code == 0 and (count is None or bool(re.search(rf'^# pass {count}$', output.decode(errors='replace'), re.M)))
        (folder / (name + '.log')).write_bytes(output)
        checks.append({'name': name, 'status': 'PASS' if passed else 'FAIL', 'exit_code': code,
                       'required_pass_count': count, 'log_sha256': hashlib.sha256(output).hexdigest()})
        if name == 'build':
            build_ok = passed
        if not passed:
            diagnostics.append(name + ':\n' + output.decode(errors='replace')[-5000:])
    write(folder / 'checks.json', checks)
    return checks, '\n'.join(diagnostics)[-16000:], changed


def execute(spec, cfg, frozen, codex, lock_fd, *, snapshot_fn=None, prompt_fn=None, verify_fn=None):
    folder = STATE / spec['id']
    evidence = EVIDENCE / spec['id']
    if folder.exists() or evidence.exists():
        raise RuntimeError('Refusing duplicate or uncertain benchmark execution: ' + spec['id'])
    folder.mkdir(parents=True)
    evidence.mkdir(parents=True)
    start = time.monotonic()
    deadline = start + 900
    result = spec | {'state': 'running', 'started_at': utc(), 'attempts': [], 'human_solution_edits': 0,
                     'human_repair_hints': 0, 'max_model_calls': 2}
    write(evidence / 'result.json', result)  # persists before export/model; restart never reruns
    workspace = folder / 'workspace'
    stop = False
    try:
        pinned, hashes = (snapshot_fn or snapshot)(workspace, frozen['starter_commit'])
        home = folder / 'codex-home'
        home.mkdir(mode=0o700)
        (home / 'auth.json').symlink_to(Path.home() / '.codex/auth.json')
        result.update({'local_starter_commit': pinned, 'starter_files_sha256': hashes,
                       'isolation_probe': probe(workspace, cfg, folder / 'attempt-1/codex.jsonl')})
        make_prompt = prompt_fn or prompt
        initial = make_prompt(spec['arm'], workspace, cfg, frozen)
        result['initial_prompt_sha256'] = hashlib.sha256(initial.encode()).hexdigest()
        result['normalized_common_prompt_sha256'] = hashlib.sha256(make_prompt('A', Path('WORKSPACE'), cfg, frozen).encode()).hexdigest()
        result['permission_options'] = permission_options(workspace, cfg)
        result['permissions_sha256'] = hashlib.sha256(json.dumps(permission_options(Path('WORKSPACE'), cfg)).encode()).hexdigest()
        (folder / 'initial-prompt.txt').write_text(initial)
        feedback = ''
        for number in (1, 2):
            attempt_folder = folder / f'attempt-{number}'
            attempt_folder.mkdir()
            log = attempt_folder / 'codex.jsonl'
            call_start = time.monotonic()
            attempt = {'number': number, 'started_at': utc()}
            result['attempts'].append(attempt)
            write(evidence / 'result.json', result)
            error = None
            try:
                runner.run_codex(codex, workspace, max(1, deadline - time.monotonic()), lock_fd,
                    initial + feedback, event_log=log, extra_args=OPTIONS + permission_options(workspace, cfg),
                    execution_home=home, permission_profile='benchmark')
            except (runner.RunnerError, OSError, subprocess.TimeoutExpired) as exc:
                error = type(exc).__name__  # no raw events/credentials in public evidence
            attempt['model_seconds'] = round(time.monotonic() - call_start, 3)
            attempt['finished_at'] = utc()
            attempt['usage'], stop = metrics(log)
            if error:
                attempt.update({'execution_error': error, 'passed': False})
                result['state'] = 'blocked' if stop else 'failed'
                break
            checks, diagnostics, changed = (verify_fn or verify)(workspace, pinned, cfg, attempt_folder, deadline)
            attempt.update({'checks': checks, 'passed': all(c['status'] == 'PASS' for c in checks)})
            for name in ['checks.json', *(c['name'] + '.log' for c in checks if c['status'] != 'BLOCKED')]:
                dest = evidence / f'attempt-{number}' / name
                dest.parent.mkdir(exist_ok=True)
                shutil.copyfile(attempt_folder / name, dest)
            write(evidence / 'result.json', result)
            if attempt['passed']:
                result['state'] = 'passed'
                break
            result['state'] = 'failed'
            feedback = '\nOne permitted repair. Same scope/limits. Actual independent failures:\n' + diagnostics
            if time.monotonic() >= deadline:
                break
        result['changed_files'] = books.scope(workspace, pinned)
        base.git(workspace, 'add', '--', 'apps/books/src')
        diff = base.git(workspace, 'diff', '--cached', '--binary', pinned)
        (evidence / 'change.diff').write_text(diff + '\n')
        base.git(workspace, '-c', 'user.name=Benchmark', '-c', 'user.email=benchmark@localhost',
                 'commit', '--quiet', '-m', 'Retain benchmark result')
        result['solution_commit'] = base.git(workspace, 'rev-parse', 'HEAD')
        books.scope(workspace, pinned, committed=True)
    except Exception as exc:
        result.update({'state': 'blocked' if stop else 'failed', 'host_error': type(exc).__name__})
        # Always retain the attempted source, even if unsafe scope or no diff prevents a commit.
    finally:
        source = workspace / 'apps/books/src'
        if source.exists():
            result['source_sha256'] = {}
            if not source.is_symlink():
                for p in source.rglob('*'):
                    if p.is_file() and not p.is_symlink() and not any(x.is_symlink() for x in p.parents):
                        dest = evidence / 'src' / p.relative_to(source)
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(p, dest)
                        result['source_sha256'][str(p.relative_to(source))] = books.digest(p)
        result.update({'finished_at': utc(), 'end_to_end_seconds': round(time.monotonic() - start, 3),
                       'first_attempt_success': bool(result['attempts'] and result['attempts'][0].get('passed')),
                       'final_success': result['state'] == 'passed',
                       'repair_attempts': max(0, len(result['attempts']) - 1), 'stop_for_usage_or_model_limit': stop})
        write(evidence / 'result.json', result)
    return result


def main():
    protocol = json.loads((BENCH / 'protocol.json').read_text())
    frozen = json.loads((ROOT / books.BENCH / 'inputs.json').read_text())
    cfg = books.config(ROOT)
    books.preflight(ROOT, frozen['payload'])
    codex = shutil.which('codex')
    if not codex:
        raise RuntimeError('Existing Codex executable unavailable')
    preflight = json.loads((STATE / 'preflight.json').read_text())
    environment = json.loads((ROOT / books.BENCH / 'environment.json').read_text())
    if (preflight['config_sha256'] != environment['configuration_sha256']
            or subprocess.check_output([codex, '--version'], text=True).strip() != environment['codex']
            or subprocess.check_output([cfg['node'], '--version'], text=True).strip() != environment['node']):
        raise RuntimeError('Benchmark environment changed')
    STATE.mkdir(parents=True, exist_ok=True)
    with runner.workspace_lock(STATE) as lock_fd:
        manifest = EVIDENCE / 'manifest.json'
        if manifest.exists():
            raise RuntimeError('Benchmark already started; do not repeat measured calls')
        probe_workspace = STATE / 'native-preflight'
        probe_workspace.mkdir(exist_ok=True)
        # Exercise the actual CLI permission profile before any model call.
        probe(probe_workspace, cfg, STATE / 'preflight.jsonl')
        write(manifest, {'protocol': protocol, 'cli_options': OPTIONS, 'codex': codex,
              'environment': environment, 'preflight': preflight, 'created_at': utc(),
              'input_sha256': {str(p.relative_to(ROOT)): books.digest(p)
                 for p in [ROOT / books.BENCH / 'inputs.json', BENCH / 'protocol.json', BENCH / 'rubric.md',
                           BENCH / 'project-instructions.md', ROOT / 'scripts/benchmark.py', ROOT / 'scripts/poc_runner.py']}})
        for spec in protocol['order']:
            # No automatic resume: even an uncertain previous call must be reviewed as evidence.
            result = execute(spec, cfg, frozen, codex, lock_fd)
            print(json.dumps({k: result[k] for k in ['id', 'state', 'end_to_end_seconds', 'repair_attempts']}), flush=True)
            if result['stop_for_usage_or_model_limit'] or result.get('host_error') or result['state'] == 'blocked':
                break


if __name__ == '__main__':
    main()
