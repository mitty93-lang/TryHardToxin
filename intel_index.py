"""Normalize public defensive intelligence into inert, provenance-tagged records."""
import re
from urllib.parse import urlsplit

CVE = re.compile(r'CVE-\d{4}-\d{4,}')
ATTACK = {'attack-pattern': re.compile(r'T\d{4}(?:\.\d{3})?'),
          'malware': re.compile(r'S\d{4}'), 'tool': re.compile(r'S\d{4}')}


def mappings(obj):
    return (x for x in obj if isinstance(x, dict)) if isinstance(obj,list) else ()


def mobile_records(bundle):
    """Only explicitly Android-scoped, active MITRE records; no procedures or payloads."""
    records={}
    for x in mappings(bundle.get('objects') if isinstance(bundle,dict) else []):
        kind=x.get('type')
        if not isinstance(kind,str) or kind not in ATTACK or x.get('revoked') or x.get('x_mitre_deprecated'): continue
        platforms=x.get('x_mitre_platforms')
        if not isinstance(platforms,list) or 'Android' not in platforms: continue
        name=x.get('name')
        if not isinstance(name,str) or not name.strip(): continue
        for ref in mappings(x.get('external_references')):
            ident=ref.get('external_id')
            ref_source=ref.get('source_name')
            domains=x.get('x_mitre_domains')
            scoped=isinstance(domains,list) and domains == ['mobile-attack']
            legacy=ref_source=='mitre-mobile-attack' and (domains is None or scoped)
            current=ref_source=='mitre-attack' and scoped
            if not (legacy or current) or not isinstance(ident,str) or not ATTACK[kind].fullmatch(ident): continue
            url='https://attack.mitre.org/'+('techniques/'+ident.replace('.','/') if kind=='attack-pattern' else 'software/'+ident)+'/'
            records[ident]={'id':ident,'name':name[:256],'kind':kind,'url':url,'platform':'Android'}
    return [records[k] for k in sorted(records)]


def public_index(intel):
    """Candidate index across public advisories, not a device-specific verdict."""
    intel=intel if isinstance(intel,dict) else {}
    sources=intel.get('sources',{})
    if not isinstance(sources,dict): sources={}
    cves={}
    def add(ids, source, url, month=None):
        if not isinstance(ids,list) or not isinstance(url,str): return
        try: parsed=urlsplit(url)
        except ValueError: return
        if parsed.scheme!='https' or parsed.hostname not in ('source.android.com','security.samsungmobile.com') or parsed.username or parsed.password: return
        for ident in ids:
            if not isinstance(ident,str) or not CVE.fullmatch(ident): continue
            row=cves.setdefault(ident,{'id':ident,'references':[],'kev':False,'device_applicability':'unverified'})
            ref={'source':source,'url':url,'month':month}
            if ref not in row['references']: row['references'].append(ref)
    for b in mappings(intel.get('bulletins')):
        if 'error' not in b and b.get('source') in ('aosp','pixel'):
            add(b.get('cves'),b['source'],b.get('url'),b.get('month'))
    for source in ('samsung','android17qpr2'):
        s=sources.get(source)
        if isinstance(s,dict) and s.get('status')=='ok':add(s.get('cves'),source,s.get('url'))
    kev={x.get('id') for x in mappings(intel.get('kev')) if isinstance(x.get('id'),str) and CVE.fullmatch(x['id'])}
    for ident,row in cves.items():row['kev']=ident in kev
    mobile={}
    for x in mappings(intel.get('mobile_records')):
        ident=x.get('id');kind=x.get('kind');name=x.get('name')
        if not isinstance(kind,str) or kind not in ATTACK or not isinstance(ident,str) or not ATTACK[kind].fullmatch(ident) or not isinstance(name,str) or x.get('platform')!='Android':continue
        url='https://attack.mitre.org/'+('techniques/'+ident.replace('.','/') if kind=='attack-pattern' else 'software/'+ident)+'/'
        mobile[ident]={'id':ident,'kind':kind,'name':name[:256],'url':url,'platform':'Android'}
    return {'schema':1,'feed_time':intel.get('time'),'feed_status':{k:v.get('status','unknown') for k,v in sources.items() if isinstance(v,dict)},
            'cves':[cves[k] for k in sorted(cves)],'mobile':[mobile[k] for k in sorted(mobile)],
            'counts':{'candidate_cves':len(cves),'kev_overlap':sum(x['kev'] for x in cves.values()),'android_techniques':sum(x['kind']=='attack-pattern' for x in mobile.values()),'android_software':sum(x['kind'] in ('malware','tool') for x in mobile.values())},
            'note':'Public source coverage only; absent entries or undisclosed zero-days are not evidence of safety.'}
