#!/usr/bin/env python3
"""Inventory a recovered-to-original source replacement without editing runtime code.

This is a lexical review aid, not a C parser or an automatic semantic merger.
All four snapshots are immutable Git objects. Function names, hashes and exact
diffs preserve evidence; overlapping changes always require explicit review.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import difflib
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile


TOKEN = re.compile(
    r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|'
    r'[A-Za-z_][A-Za-z_0-9]*|\d+(?:\.\d+)?|>>=|<<=|->|\+\+|--|'
    r'==|!=|<=|>=|&&|\|\||<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|[^\s]',
    re.DOTALL,
)
PREPROCESSOR = re.compile(r'^[ \t]*\#(?:[^\n]*\\\n)*[^\n]*(?:\n|$)', re.MULTILINE)
CALL = re.compile(r'\b([A-Za-z_]\w*)\s*\(')
NONFUNCTION = {'if', 'while', 'switch', 'for', '__attribute__', '__declspec'}


def normalized(text):
    return tuple(m.group() for m in TOKEN.finditer(text)
                 if not m.group().startswith(('//', '/*')))


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def code_mask(text):
    """Preserve positions while hiding comments, literals and directive lines."""
    def hide(match):
        return re.sub(r'[^\n]', ' ', match.group())
    text = TOKEN.sub(lambda m: hide(m) if m.group().startswith(('//', '/*', '"', "'"))
                    else m.group(), text)
    return PREPROCESSOR.sub(hide, text)


@dataclass
class Function:
    name: str
    start: int
    end: int
    line: int
    text: str

    @property
    def tokens(self):
        return normalized(self.text)

    @property
    def token_hash(self):
        return digest(json.dumps(self.tokens, ensure_ascii=True))


def functions(text):
    """Find ordinary top-level C/C++ definitions; report ambiguous constructs."""
    masked = code_mask(text)
    found, diagnostics = [], []
    depth, boundary, active = 0, 0, None
    # Alternative preprocessor branches share their entry brace depth. A plain
    # brace counter would double-count `#if ... if (...) { #else if (...) {`.
    # Visit every branch for evidence, restoring the branch entry at #else.
    literal_mask = TOKEN.sub(lambda m: re.sub(r'[^\n]', ' ', m.group())
                            if m.group().startswith(('//', '/*', '"', "'")) else m.group(), text)
    events = [(m.start(), m.group()) for m in re.finditer(r'[{};]', masked)]
    events += [(m.start(), m.group()) for m in PREPROCESSOR.finditer(literal_mask)]
    conditionals = []
    for pos, char in sorted(events):
        if char.lstrip().startswith('#'):
            directive = re.match(r'\s*#\s*(\w+)', char).group(1)
            if directive in ('if', 'ifdef', 'ifndef'):
                conditionals.append({'entry': (depth, boundary, active), 'ends': []})
            elif directive in ('else', 'elif') and conditionals:
                group = conditionals[-1]
                group['ends'].append((depth, boundary, active))
                depth, boundary, active = group['entry']
                if depth == 0:
                    # A top-level alternative starts after this directive;
                    # scanning the earlier branch would invent its old name
                    # and overlap an already-recorded function span.
                    boundary = pos + len(char)
            elif directive == 'endif' and conditionals:
                group = conditionals.pop()
                group['ends'].append((depth, boundary, active))
                depths = {state[0] for state in group['ends']}
                if len(depths) > 1:
                    diagnostics.append({'line': text.count('\n', 0, pos) + 1,
                                        'reason': 'conditional branches have different brace depths'})
                depth, boundary, active = group['ends'][0]
                if depth == 0:
                    boundary = pos + len(char)
            continue
        if char == '{':
            if depth == 0:
                header = masked[boundary:pos]
                calls = list(CALL.finditer(header))
                # Initializers, aggregates, namespaces and function-pointer
                # objects must not become invented function definitions.
                if calls and '=' not in header and not re.search(r'\btypedef\b', header):
                    call = calls[0]
                    name = call.group(1)
                    if name not in NONFUNCTION and header[:call.start()].strip():
                        start = boundary + len(header) - len(header.lstrip())
                        active = (name, start)
            depth += 1
        elif char == '}':
            depth -= 1
            if depth < 0:
                diagnostics.append({'line': text.count('\n', 0, pos) + 1,
                                    'reason': 'unmatched closing brace; inspect preprocessor branches'})
                depth = 0
            if depth == 0:
                if active:
                    name, start = active
                    found.append(Function(name, start, pos + 1,
                                          text.count('\n', 0, start) + 1, text[start:pos + 1]))
                    active = None
                boundary = pos + 1
        elif char == ';' and depth == 0:
            boundary = pos + 1
    if depth:
        diagnostics.append({'line': text.count('\n') + 1,
                            'reason': 'unclosed braces; inspect preprocessor branches'})
    counts = Counter(f.name for f in found)
    for name, count in sorted(counts.items()):
        if count > 1:
            diagnostics.append({'name': name, 'reason': 'multiple definitions / preprocessor variants',
                                'count': count})
    return found, diagnostics


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def resolve(repo, ref):
    return git(repo, 'rev-parse', '--verify', ref + '^{commit}').decode().strip()


def snapshot(repo, ref, paths):
    data = git(repo, 'archive', '--format=tar', ref, '--', *paths)
    result = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for item in archive:
            if item.isfile() and Path(item.name).suffix in ('.c', '.cpp', '.h', '.asm'):
                raw = archive.extractfile(item).read()
                try:
                    text = raw.decode('utf-8')
                except UnicodeDecodeError:
                    # Some historical comments use legacy byte encodings.
                    # Latin-1 is lossless and avoids guessing replacements.
                    text = raw.decode('latin-1')
                result[item.name] = text.replace('\r\n', '\n')
    return result


def changed_paths(repo, before, after):
    return git(repo, 'diff', '--name-only', '-z', before, after).decode().split('\0')[:-1]


def map_path(path):
    if path.startswith(('cards/', 'functions/')) or path in ('ManalinkEh.asm', 'manalink.h'):
        return 'src/manalinkeh/' + path, 'imported-engine'
    if path in ('defs.h', 'Expansions.h', 'card_id.h', 'stypes.h', 'subtypes.h'):
        return 'src/' + path, 'shared-header'
    if path == 'card_ext.h':
        return 'src/defs.h', 'embedded-extension-definition'
    for original, current in [('drawcardlib/', 'src/drawcardlib-modded/'),
                               ('cardartlib/', 'src/cardartlib-modded/'),
                               ('deck/', 'src/deckdll-modded/')]:
        if path.startswith(original):
            if path.endswith(('.c', '.cpp', '.h')):
                return current + path[len(original):], 'host-library'
    return None, 'legacy-build-or-injection-reference'


def same(a, b):
    return a is not None and b is not None and a.tokens == b.tokens


def locate(snap, path, name, allow_odyssey=False):
    options = [f for f in snap.get(path, []) if f.name == name]
    if not options and allow_odyssey and path == 'cards/odissey.c':
        path = 'cards/odyssey.c'
        options = [f for f in snap.get(path, []) if f.name == name]
    if len(options) == 1:
        return path, options[0]
    return path, None


def function_record(fn, path):
    return None if fn is None else {'path': path, 'line': fn.line, 'sha256': digest(fn.text),
                                   'token_sha256': fn.token_hash}


def unified(before, after, old_name, new_name):
    return ''.join(difflib.unified_diff(before.splitlines(keepends=True),
                                      after.splitlines(keepends=True),
                                      fromfile=old_name, tofile=new_name))


def build_inventory(recovered, imported, current, original, upstream_changes, local_changes):
    parsed, parse_issues = {}, []
    for label, tree in [('recovered', recovered), ('imported', imported),
                        ('current', current), ('original', original)]:
        parsed[label] = {}
        for path, text in tree.items():
            relative = path.removeprefix('src/manalinkeh/') if label in ('imported', 'current') else path
            if relative.startswith(('cards/', 'functions/')) and relative.endswith(('.c', '.cpp')):
                fns, issues = functions(text)
                parsed[label][relative] = fns
                parse_issues.extend(dict(snapshot=label, path=relative, **issue) for issue in issues)
    records = []
    port_records = []
    for path in sorted(set(parsed['recovered']) | set(parsed['imported'])):
        names = sorted({f.name for f in parsed['recovered'].get(path, [])}
                       | {f.name for f in parsed['imported'].get(path, [])})
        for name in names:
            raw_path, raw = locate(parsed['recovered'], path, name)
            imp_path, imp = locate(parsed['imported'], path, name)
            if same(raw, imp) or (raw is None and imp is None):
                continue
            true_path, true = locate(parsed['original'], path, name, allow_odyssey=True)
            port_records.append({'name': name, 'local_path': 'src/manalinkeh/' + path,
                                 'recovered': function_record(raw, raw_path),
                                 'imported': function_record(imp, 'src/manalinkeh/' + imp_path),
                                 'original': function_record(true, true_path),
                                 'disposition': 'review-original-port-adaptation'})
    # Review every function changed after the port, including same-name moves
    # from the removed misspelling into the complete original set file.
    for path in sorted(set(parsed['imported']) | set(parsed['current'])):
        names = sorted({f.name for f in parsed['imported'].get(path, [])}
                       | {f.name for f in parsed['current'].get(path, [])})
        for name in names:
            old_path, old = locate(parsed['imported'], path, name)
            now_path, now = locate(parsed['current'], path, name)
            if same(old, now):
                continue
            if old is None and now is None:
                # Multiple conditional definitions must be reviewed as a file.
                continue
            raw_path, raw = locate(parsed['recovered'], path, name)
            true_path, true = locate(parsed['original'], path, name, allow_odyssey=True)
            if now is None:
                disposition = 'locally-removed-review-upstream'
            elif true is None:
                disposition = 'local-helper-or-missing-upstream-review'
            elif same(now, true):
                disposition = 'already-identical-to-original'
            elif same(raw, true):
                disposition = 'upstream-body-unchanged-carry-local-fix'
            elif same(old, true):
                disposition = 'original-matches-port-base-carry-local-fix'
            else:
                disposition = 'both-changed-manual-review'
            if path == 'cards/odissey.c' and true is not None:
                disposition = 'move-local-fix-to-odyssey'
            records.append({'name': name, 'local_path': 'src/manalinkeh/' + path,
                            'disposition': disposition,
                            'recovered': function_record(raw, raw_path),
                            'imported': function_record(old, 'src/manalinkeh/' + old_path),
                            'current': function_record(now, 'src/manalinkeh/' + now_path),
                            'original': function_record(true, true_path)})
    files = []
    for path in upstream_changes:
        destination, kind = map_path(path)
        files.append({'upstream_path': path, 'local_path': destination, 'kind': kind,
                      'upstream_deleted': path in recovered and path not in original,
                      'local_changed_since_import': destination in local_changes if destination else False,
                      'local_path_exists': destination in current if destination else False,
                      'recovered_sha256': digest(recovered[path]) if path in recovered else None,
                      'original_sha256': digest(original[path]) if path in original else None})
    return {'files': files, 'local_function_changes': records,
            'original_port_function_changes': port_records,
            'parse_diagnostics': parse_issues,
            'function_counts': {k: sum(len(v) for v in tree.values()) for k, tree in parsed.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--upstream', type=Path, required=True)
    parser.add_argument('--recovered-ref', default='c6797b6061f69ac0c21efaac3f6500b783ec9f70')
    parser.add_argument('--import-ref', default='6f5a17b2')
    parser.add_argument('--local-ref', default='HEAD')
    parser.add_argument('--original-ref', default='77d31488738e3895311dff9d85e17460f1200552')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    refs = {'recovered': resolve(args.upstream, args.recovered_ref),
            'imported': resolve(args.local, args.import_ref),
            'current': resolve(args.local, args.local_ref),
            'original': resolve(args.upstream, args.original_ref)}
    print('Reading immutable source snapshots...', flush=True)
    upstream_paths = ['cards', 'functions', 'defs.h', 'Expansions.h', 'card_id.h',
                      'stypes.h', 'subtypes.h', 'manalink.h', 'ManalinkEh.asm',
                      'drawcardlib', 'cardartlib', 'deck']
    recovered = snapshot(args.upstream, refs['recovered'], upstream_paths)
    original = snapshot(args.upstream, refs['original'], upstream_paths + ['card_ext.h'])
    local_paths = ['src/manalinkeh', 'src/defs.h', 'src/Expansions.h', 'src/card_id.h',
                   'src/stypes.h', 'src/subtypes.h', 'src/drawcardlib-modded',
                   'src/cardartlib-modded', 'src/deckdll-modded']
    imported = snapshot(args.local, refs['imported'], local_paths)
    current = snapshot(args.local, refs['current'], local_paths)
    upstream_changes = changed_paths(args.upstream, refs['recovered'], refs['original'])
    local_changes = changed_paths(args.local, refs['imported'], refs['current'])
    print('Indexing functions and local fixes...', flush=True)
    report = build_inventory(recovered, imported, current, original, upstream_changes, local_changes)
    report.update(version=1, snapshots=refs,
                  local_commit_count=int(git(args.local, 'rev-list', '--count', refs['imported'] + '..' + refs['current'])),
                  local_changed_paths=local_changes,
                  warning='Lexical inventory only. No function is semantically approved or automatically replaced.')
    report['summary'] = {
        'upstream_changed_files': len(upstream_changes),
        'local_changed_files': len(local_changes),
        'changed_functions': len(report['local_function_changes']),
        'original_port_changed_functions': len(report['original_port_function_changes']),
        'function_dispositions': dict(sorted(Counter(f['disposition'] for f in report['local_function_changes']).items())),
        'upstream_file_kinds': dict(sorted(Counter(f['kind'] for f in report['files']).items())),
        'parse_diagnostics': len(report['parse_diagnostics']),
    }
    output = args.output.resolve()
    if output.exists():
        parser.error('Output directory already exists; choose a fresh directory to preserve prior evidence')
    output.mkdir(parents=True)
    (output / 'inventory.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    # Full source diffs retain preprocessor changes, declarations and globals
    # that a function-only inventory cannot safely classify.
    (output / 'local-fixes.patch').write_bytes(git(args.local, 'diff', '--binary', refs['imported'], refs['current'], '--', *local_paths))
    (output / 'original-port.patch').write_text(''.join(
        unified(recovered[p], imported[dest], 'recovered/' + p, 'imported/' + dest)
        for p in sorted(recovered)
        if (dest := map_path(p)[0]) in imported and recovered[p] != imported[dest]), encoding='utf-8')
    # Function-by-function post-import patches grouped by source file are
    # smaller review units than decompiled-to-original whole-file diffs.
    grouped = defaultdict(list)
    for item in report['local_function_changes']:
        grouped[item['local_path']].append(item)
    patch_dir = output / 'function-patches'
    patch_dir.mkdir()
    for path, items in grouped.items():
        chunks = []
        before = {f.name: f for f in functions(imported.get(path, ''))[0]}
        after = {f.name: f for f in functions(current.get(path, ''))[0]}
        for item in items:
            name = item['name']
            chunks.append(unified(before[name].text + '\n' if name in before else '',
                                  after[name].text + '\n' if name in after else '',
                                  'imported/' + path + ':' + name, 'current/' + path + ':' + name))
        (patch_dir / (path.replace('/', '__') + '.patch')).write_text(''.join(chunks), encoding='utf-8')
    markdown = ['# Real October 2022 source reconciliation inventory', '',
                'This is a review inventory, not an applied source update or semantic approval.', '',
                '## Pinned snapshots', '']
    markdown += [f'- {key}: `{value}`' for key, value in refs.items()]
    markdown += ['', '## Counts', '', f"- Commits after this checkout\'s import: {report['local_commit_count']}",
                 f"- Changed local functions/helpers after import: {report['summary']['changed_functions']}",
                 f"- Function/helper changes in the original port: {report['summary']['original_port_changed_functions']}",
                 f"- Parser diagnostics requiring file-level review: {len(report['parse_diagnostics'])}", '',
                 '| Classification | Functions |', '|---|---:|']
    markdown += [f'| {k} | {v} |' for k, v in report['summary']['function_dispositions'].items()]
    markdown += ['', '## Removed misspelling: move fixes before deleting', '',
                 '| Function | Current line | Original destination |', '|---|---:|---|']
    for item in report['local_function_changes']:
        if item['local_path'].endswith('/odissey.c'):
            dest = item['original']
            markdown.append(f"| `{item['name']}` | {item['current']['line'] if item['current'] else '-'} | "
                            + (f"`{dest['path']}:{dest['line']}`" if dest else '**Needs manual mapping**') + ' |')
    markdown += ['', '## Evidence', '',
                 '- `inventory.json`: file mappings, function locations and hashes, all parser diagnostics.',
                 '- `local-fixes.patch`: full local source delta after the original port.',
                 '- `original-port.patch`: raw recovery versus initial port, including host adaptations.',
                 '- `function-patches/`: post-import changes grouped into function-level review units.',
                 '', 'Tests and generated registry data are preserved in the checkpoint; this tool changes neither.',
                 'Conditional definitions and changes outside function bodies must be reviewed with the full patches.', '']
    (output / 'README.md').write_text('\n'.join(markdown), encoding='utf-8')
    print(json.dumps(report['summary'], indent=2), flush=True)
    print('Inventory:', output, flush=True)


if __name__ == '__main__':
    main()
