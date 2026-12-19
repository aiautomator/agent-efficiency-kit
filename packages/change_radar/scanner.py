"""Local static dependency and change-impact analysis."""
from __future__ import annotations
import ast
from collections import defaultdict, deque
import os
from pathlib import Path
import re
from .models import ChangeReport, ImportReference, RiskFlag, TargetImpact

PY={".py"}
JS={".js",".jsx",".mjs",".cjs",".ts",".tsx",".mts",".cts"}
SUFFIXES=PY|JS
IGNORE={".git",".hg",".svn","node_modules","vendor","dist","build",".next",".nuxt","coverage",".venv","venv","__pycache__",".mypy_cache",".pytest_cache",".tox",".turbo"}
MAX_BYTES=1_500_000
JS_RE=re.compile(r"""(?:\bfrom\s*|\bimport\s*\(\s*|\brequire\s*\(\s*)["'](\.{1,2}/[^"'\n]+)["']|\bimport\s*["'](\.{1,2}/[^"'\n]+)["']""")
EXTS=(".ts",".tsx",".js",".jsx",".mts",".cts",".mjs",".cjs",".json")

def _is_test(path):
    parts={p.lower() for p in Path(path).parts}
    name=Path(path).name.lower()
    return bool({"test","tests","__tests__","spec","specs"}&parts or name.startswith(("test_","spec_")) or ".test." in name or ".spec." in name)

def _collect(root):
    result=[]
    for current,dirs,names in os.walk(root,followlinks=False):
        base=Path(current)
        dirs[:]=[d for d in dirs if d not in IGNORE and not (base/d).is_symlink()]
        for name in names:
            path=base/name
            if path.is_symlink() or path.suffix.lower() not in SUFFIXES:
                continue
            try:
                if path.stat().st_size<=MAX_BYTES: result.append(path)
            except OSError: pass
    return sorted(result)

def _module_keys(path,root):
    parts=list(path.relative_to(root).with_suffix("").parts)
    if parts and parts[-1]=="__init__": parts.pop()
    if not parts: return set()
    keys={".".join(parts)}
    if parts[0] in {"src","app","lib","packages"} and len(parts)>1:
        keys.add(".".join(parts[1:]))
    return keys

def _resolve_py(path,root,index,module,level):
    parts=list(path.relative_to(root).with_suffix("").parts[:-1])
    if level:
        count=max(level-1,0)
        parts=parts[:-count] if count and count<len(parts) else ([] if count else parts)
        if module: parts.extend(module.split("."))
        key=".".join(parts)
    else: key=module or ""
    return index.get(key)

def _resolve_js(path,root,spec,known):
    base=(path.parent/spec).as_posix()
    p=Path(base)
    candidates=[base]
    if p.suffix:
        candidates += [base+ext for ext in EXTS if not base.lower().endswith(ext)]
    else:
        candidates += [base+ext for ext in EXTS]
        candidates += [(p/("index"+ext)).as_posix() for ext in EXTS]
    for candidate in candidates:
        try: rel=(root/candidate).resolve().relative_to(root).as_posix()
        except (ValueError,OSError): continue
        if rel in known: return rel
    return None

def _imports(root,paths):
    relative={p.relative_to(root).as_posix():p for p in paths}
    index={}
    for p in paths:
        if p.suffix.lower()==".py":
            rel=p.relative_to(root).as_posix()
            for key in _module_keys(p,root): index.setdefault(key,rel)
    refs=[]; errors=[]; py_count=js_count=0
    for p in paths:
        rel=p.relative_to(root).as_posix()
        try: source=p.read_text(encoding="utf-8")
        except (OSError,UnicodeError) as exc:
            errors.append({"file":rel,"error":f"Unable to read source: {exc}"}); continue
        if p.suffix.lower() in PY:
            py_count+=1
            try: tree=ast.parse(source,filename=rel)
            except SyntaxError as exc:
                errors.append({"file":rel,"error":f"Python syntax parse failed at line {exc.lineno}: {exc.msg}"}); continue
            for node in ast.walk(tree):
                if isinstance(node,ast.Import):
                    for alias in node.names:
                        target=_resolve_py(p,root,index,alias.name,0)
                        if target: refs.append(ImportReference(rel,target,node.lineno,alias.name))
                elif isinstance(node,ast.ImportFrom):
                    target=_resolve_py(p,root,index,node.module,node.level)
                    if target: refs.append(ImportReference(rel,target,node.lineno,node.module or "."*node.level))
                    if node.module:
                        for alias in node.names:
                            child=index.get(node.module+"."+alias.name)
                            if child: refs.append(ImportReference(rel,child,node.lineno,node.module+"."+alias.name))
                    elif node.level:
                        package=list(p.relative_to(root).with_suffix("").parts[:-1])
                        count=max(node.level-1,0)
                        package=package[:-count] if count and count<len(package) else ([] if count else package)
                        for alias in node.names:
                            child=index.get(".".join(package+[alias.name]))
                            if child: refs.append(ImportReference(rel,child,node.lineno,"."*node.level+alias.name))
        else:
            js_count+=1
            for match in JS_RE.finditer(source):
                spec=match.group(1) or match.group(2)
                target=_resolve_js(p,root,spec,set(relative))
                if target: refs.append(ImportReference(rel,target,source.count("\n",0,match.start())+1,spec))
    unique={(x.importer,x.imported_file,x.line,x.specifier):x for x in refs}
    return sorted(unique.values(),key=lambda x:(x.imported_file,x.importer,x.line)),errors,py_count,js_count

def _risks(target):
    parts={p.lower() for p in Path(target).parts}
    name=Path(target).name.lower()
    rules=[
      ({"migration","migrations","schema","database","db"},"database","high","Path suggests a database schema or migration change."),
      ({"auth","authentication","authorization","security","permission","permissions"},"security","high","Path suggests authentication, authorization, or security-sensitive behavior."),
      ({"routes","route","api","controller","controllers","handler","handlers"},"api-contract","medium","Path suggests an API, route, controller, or request-handler surface."),
      ({"config","configuration","infra","infrastructure","deploy","deployment"},"configuration","medium","Path suggests runtime, infrastructure, or deployment configuration."),
    ]
    flags=[RiskFlag(cat,sev,msg) for marks,cat,sev,msg in rules if parts&marks or any(x in name for x in marks)]
    if name in {"package.json","package-lock.json","pnpm-lock.yaml","yarn.lock","pyproject.toml","requirements.txt","poetry.lock"}:
        flags.append(RiskFlag("dependency","medium","File controls or records project dependencies."))
    return tuple(flags)

def _dependants(target,reverse):
    direct=set(reverse.get(target,set())); seen=set(direct); queue=deque(direct); indirect=set()
    while queue:
        current=queue.popleft()
        for user in reverse.get(current,set()):
            if user!=target and user not in seen:
                seen.add(user); indirect.add(user); queue.append(user)
    return direct,indirect

def analyze_changes(root:Path,targets:list[Path])->ChangeReport:
    """Analyze target-file impact without writing files or executing project code."""
    root=root.resolve()
    if not root.is_dir(): raise ValueError(f"Project root is not a directory: {root}")
    if not targets: raise ValueError("At least one changed target file is required.")
    normalized=[]
    for target in targets:
        candidate=target if target.is_absolute() else root/target
        if candidate.is_symlink(): raise ValueError(f"Refusing to analyze a symbolic link: {candidate}")
        resolved=candidate.resolve()
        try: rel=resolved.relative_to(root).as_posix()
        except ValueError as exc: raise ValueError(f"Target is outside the project root: {target}") from exc
        if not resolved.is_file(): raise ValueError(f"Target file does not exist: {target}")
        normalized.append(rel)
    paths=_collect(root)
    refs,errors,py_count,js_count=_imports(root,paths)
    reverse=defaultdict(set)
    for ref in refs: reverse[ref.imported_file].add(ref.importer)
    source_paths={p.relative_to(root).as_posix() for p in paths}
    cache={}; impacts=[]
    for target in sorted(set(normalized)):
        direct,indirect=_dependants(target,reverse)
        tests={p:"import-dependency" for p in direct|indirect if _is_test(p)}
        stem=Path(target).stem.lower()
        for p in source_paths:
            if p in tests or not _is_test(p) or not stem or stem not in Path(p).stem.lower(): continue
            try: text=cache.setdefault(p,(root/p).read_text(encoding="utf-8").lower())
            except (OSError,UnicodeError): continue
            if stem in text or stem in Path(p).stem.lower(): tests[p]="filename/content-heuristic"
        impacts.append(TargetImpact(
            target,tuple(sorted(direct)),tuple(sorted(indirect)),
            tuple({"file":p,"match":mode} for p,mode in sorted(tests.items())),_risks(target)))
    return ChangeReport(root.as_posix(),tuple(impacts),len(paths),py_count,js_count,tuple(errors),True)
