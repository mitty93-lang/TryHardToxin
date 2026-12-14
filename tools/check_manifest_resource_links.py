"""Audit literal Android manifest resource references against an offline source set."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

CAP = 262144
REF = re.compile(r'@(?:(?P<owner>[A-Za-z][\w.]*):)?(?P<kind>[a-z][a-z0-9_]*)/(?P<name>[A-Za-z][A-Za-z0-9_.]*)', re.ASCII)
FOLDER = re.compile(r'([a-z][a-z0-9_]*)(?:-[A-Za-z0-9+_-]+)?', re.ASCII)
NAME = re.compile(r'[A-Za-z][A-Za-z0-9_.]*', re.ASCII)


def xml(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'expected ordinary XML file: {path.name}')
    with path.open('rb') as f:
        raw = f.read(CAP+1)
    if len(raw) > CAP:
        raise ValueError('XML document exceeds size limit')
    text = raw.decode('utf-8-sig')
    if re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b',text,re.I):
        raise ValueError('DTD/entity declarations not permitted')
    root = ET.fromstring(text)
    if root.tag != expected:
        raise ValueError(f'expected {expected} document')
    return root


def children(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError('expected ordinary resource directory')
    entries=[]
    for entry in path.iterdir():
        if len(entries)>=512 or entry.is_symlink():
            raise ValueError('too many entries or linked resource path')
        entries.append(entry)
    return sorted(entries)


def review(source):
    if source.is_symlink() or not source.is_dir():
        raise ValueError('expected ordinary Android source directory')
    manifest=xml(source/'AndroidManifest.xml','manifest')
    res=source/'res'
    declared=defaultdict(list)
    if res.exists() or res.is_symlink():
        for folder in children(res):
            fm=FOLDER.fullmatch(folder.name)
            if not folder.is_dir() or fm is None:
                continue
            kind=fm[1]
            for p in children(folder):
                if not p.is_file():
                    continue
                if kind=='values' and p.suffix=='.xml':
                    for child in xml(p,'resources'):
                        name, typ=child.get('name',''),child.get('type','') if child.tag in ('item','public') else child.tag
                        typ = 'array' if typ in ('string-array','integer-array') else typ
                        if child.tag=='public':
                            continue
                        if NAME.fullmatch(name) and re.fullmatch(r'[a-z][a-z0-9_]*',typ):
                            declared[typ,name].append(p.relative_to(source).as_posix())
                elif kind!='values' and p.suffix:
                    name=p.name.split('.')[0]
                    if NAME.fullmatch(name):
                        declared[kind,name].append(p.relative_to(source).as_posix())
    refs=[]
    for node in manifest.iter():
        for key, value in node.attrib.items():
            m=REF.fullmatch(value)
            if m is None:
                continue
            owner,kind,name=m.groups()
            locations=sorted(set(declared[kind,name])) if owner is None else []
            status=('framework_reference' if owner=='android' else 'external_reference') if owner else ('local_match' if locations else 'missing_local')
            refs.append({'element':node.tag,'attribute':key.split('}')[-1],'reference':value,
                         'status':status,'source_paths':locations})
    return {'references':refs,'missing_local':sum(x['status']=='missing_local' for x in refs)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source_set',type=Path)
    args=p.parse_args()
    try:
        obj=review(args.source_set)
    except (OSError, ValueError, ET.ParseError) as exc:
        p.exit(2,f'Manifest resource review unavailable: {exc}\n')
    print(json.dumps(obj,indent=2))
    raise SystemExit(int(bool(obj['missing_local'])))


if __name__=='__main__':
    main()
