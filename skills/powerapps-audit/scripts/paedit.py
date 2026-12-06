"""Safe scripted edits for pa.yaml text. Every replacement asserts how many times it matched, so a stale anchor
fails loudly instead of silently editing the wrong place.

    from paedit import Doc
    d = Doc.open('Screen_X.yaml')
    d.rep(old, new, count=1)                      # exact text
    d.rrep(pattern, new, count=1)                 # regex, new may use \\1 groups
    d.set_prop('btnSave', 'OnSelect', '=...')     # control or screen property; multi-line -> block scalar
    d.rep_in('btnSave', old, new)                 # replace only inside one control's subtree
    d.delete_ctrl('lblDead')                      # refuses if anything still references it
    d.t = d.t[:i] + d.indent_like(multi_line_formula, i) + d.t[i:]   # raw inserts keep the block indentation
    d.save('Screen_X.yaml')                       # refuses to write YAML that no longer parses
"""
import re

class Doc:
    def __init__(self, text):
        self.t = text.replace('\r\n', '\n')

    @classmethod
    def open(cls, path):
        with open(path, encoding='utf-8') as fh:
            return cls(fh.read())

    def save(self, path):
        """refuses to write a document that no longer parses as YAML (a formula line inserted without the
        block scalar's indentation is the usual cause; see indent_like)"""
        import yaml
        try:
            yaml.safe_load(self.t)
        except yaml.YAMLError as e:
            raise AssertionError(f'edit broke the YAML, not saved: {str(e).splitlines()[0]} {getattr(e, "problem_mark", "")}')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(self.t)

    def indent_like(self, text, at):
        """multi-line formula text -> continuation lines carry the indentation of the line that holds index `at`,
        so the insert stays inside the property's block scalar"""
        line = self.t[:at].split('\n')[-1]
        ind = line[:len(line) - len(line.lstrip())]
        return text.replace('\n', '\n' + ind)

    def rep(self, old, new, count=1):
        n = self.t.count(old)
        assert n == count, f'expected {count}, found {n}: {old[:140]!r}'
        self.t = self.t.replace(old, new)

    def rrep(self, pattern, new, count=1, flags=0):
        self.t, n = re.subn(pattern, new, self.t, flags=flags)
        assert n == count, f'regex expected {count}, found {n}: {pattern[:140]!r}'

    # ---- structure ----
    def _lines(self):
        return self.t.split('\n')

    def _find(self, lines, name):
        idx = [i for i, l in enumerate(lines) if l.strip() == f'- {name}:']
        if not idx:   # screen or component: a plain mapping key
            idx = [i for i, l in enumerate(lines) if re.fullmatch(r'\s*' + re.escape(name) + r':\s*', l)]
        assert len(idx) == 1, f'{name} found {len(idx)} times'
        return idx[0]

    def subtree(self, name):
        lines = self._lines(); s = self._find(lines, name)
        ind = len(lines[s]) - len(lines[s].lstrip()); e = s + 1
        while e < len(lines) and (not lines[e].strip() or len(lines[e]) - len(lines[e].lstrip()) > ind):
            e += 1
        return s, e

    def rep_in(self, name, old, new, count=1):
        lines = self._lines(); s, e = self.subtree(name)
        blk = '\n'.join(lines[s:e]); n = blk.count(old)
        assert n == count, f'{name}: expected {count}, found {n}: {old[:100]!r}'
        lines[s:e] = blk.replace(old, new).split('\n'); self.t = '\n'.join(lines)

    def set_prop(self, name, key, value):
        lines = self._lines(); i = self._find(lines, name); ci = len(lines[i]) - len(lines[i].lstrip())
        j = i + 1
        while lines[j].strip() != 'Properties:':
            assert len(lines[j]) - len(lines[j].lstrip()) > ci, f'no Properties block for {name}'
            j += 1
        pi = len(lines[j + 1]) - len(lines[j + 1].lstrip()); k = j + 1; props = []
        while k < len(lines):
            l = lines[k]; ind = len(l) - len(l.lstrip()) if l.strip() else 10 ** 6
            if ind < pi:
                break
            if ind == pi:
                props.append([l.strip().split(':', 1)[0], k, k + 1])
            else:
                props[-1][2] = k + 1
            k += 1
        if '\n' in value or ': ' in value or ' #' in value or value.rstrip().endswith(':'):
            new = [' ' * pi + f'{key}: |-'] + [' ' * (pi + 2) + v for v in value.split('\n')]
        else:
            new = [' ' * pi + f'{key}: {value}']
        hit = [p for p in props if p[0] == key]
        if hit:
            _, s, e = hit[0]; lines[s:e] = new
        else:
            after = [p for p in props if p[0] > key]
            pos = after[0][1] if after else props[-1][2]; lines[pos:pos] = new
        self.t = '\n'.join(lines)

    def delete_ctrl(self, name):
        lines = self._lines(); s, e = self.subtree(name)
        removed = [l.strip()[2:-1] for l in lines[s:e] if re.match(r'^ *- [A-Za-z_0-9]+:$', l)]
        rest = lines[:s] + lines[e:]
        for n in removed:
            hits = [l.strip()[:120] for l in rest if re.search(r'(?<![\w.])' + re.escape(n) + r'\b', l)]
            assert not hits, f'{n} is still referenced: {hits[:3]}'
        self.t = '\n'.join(rest)
        return removed
