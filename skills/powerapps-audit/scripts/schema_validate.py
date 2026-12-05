"""Stage 1: every pa.yaml file parses, has no duplicate keys, and matches Microsoft's pa.yaml v3.0 schema.
usage: schema_validate.py <screens_dir_or_file>"""
import os, sys
import yaml, jsonschema
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxlib
SCHEMA = os.path.join(HERE, '..', 'references', 'pa.schema.yaml')

def main(target):
    with open(SCHEMA, encoding='utf-8') as fh:
        validator = jsonschema.Draft7Validator(yaml.safe_load(fh))
    files = problems = 0
    for path, d, dups, err in fxlib.discover(target):
        name = fxlib.short(path, target); files += 1
        if err:
            print(f'  YAML-ERROR {name}: {err}'); problems += 1; continue
        for key, line in dups:
            print(f'  DUPLICATE-KEY {name}:{line} {key}  (YAML keeps only the last one)'); problems += 1
        errs = sorted(validator.iter_errors(d), key=lambda e: list(map(str, e.absolute_path)))
        for e in errs[:25]:
            print(f'  SCHEMA {name}: {"/".join(map(str, e.absolute_path))[-140:]} -> {e.message[:180]}')
        if len(errs) > 25:
            print(f'  ... {len(errs) - 25} more schema errors in {name}')
        problems += len(errs)
    print(f'stage1 schema: {files} files, {problems} problems')
    return problems

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1]) else 0)
