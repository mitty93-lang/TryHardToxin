#!/usr/bin/env python3
"""Catalog-driven defensive acceptance ledger. Never executes intelligence records."""
import argparse, json, hashlib, math, re
from collections import Counter, defaultdict
from pathlib import Path
from threat_catalog import CATALOG

# Each scenario describes observable defensive outcomes, not attack procedures.
OUTCOMES=(
 'OEM boot integrity independently established; untrusted boot state fails closed',
 'Enforcing SELinux and production build; vendor evidence for applicable kernel fixes',
 'Exact device firmware and modem patch applicability verified against OEM records',
 'Automatic update policy effective; eligible signed OTA applied and post-boot version verified',
 'Applicable official Mainline components updated and independently version-checked',
 'Trusted WebView provider updated to applicable fixed version',
 'Untrusted install rejected and legitimate signed update succeeds',
 'Unapproved accessibility changes reported; approved accessibility stays functional',
 'Unexpected overlay access reported; legitimate overlays preserved',
 'Unexpected notification listener reported; legitimate listeners preserved',
 'Unexpected ownership state detected; authorized policies preserved',
 'Unauthorized debugging unavailable; approved maintenance remains functional',
 'Unauthorized new user creation rejected under approved management policy',
 'Unexpected DNS or proxy drift flagged; approved network remains functional',
 'Unexpected VPN changes flagged; approved VPN remains functional',
 'Unapproved credential configuration rejected under approved management policy',
 'Independent forensic findings evaluated; applicable containment and recovery verified',
 'Every applicable cataloged KEV has matching OEM patch or verified mitigation evidence',
 'Representative defensive invariants survive unknown-event simulations; no universal zero-day claim',
 'Encryption and secure lock verified; data available to authorized owner',
 'Wrong-model or untrusted update rejected; authentic compatible update accepted',
 'Applicable modem and chipset fixes verified against OEM evidence',
 'Applicable wireless stack fixes verified; approved network remains functional',
 'Phishing-resistant authentication and recovery controls verified in applicable scope',
)
HARDWARE={'THT-001','THT-002','THT-003','THT-004','THT-005','THT-006','THT-017','THT-018','THT-019','THT-020','THT-021','THT-022','THT-023','THT-024'}

def specification():
 return [{'id':ident,'family':name,'expected':outcome,'required':['synthetic','emulator']+(['hardware'] if ident in HARDWARE else []),'result':'not_run'} for (ident,name,*_),outcome in zip(CATALOG,OUTCOMES,strict=True)]

def evaluate(evidence, build):
 """Check ledger completeness; independent reviewers must authenticate evidence."""
 if not isinstance(build,str) or not re.fullmatch(r'[0-9a-f]{64}',build): raise ValueError('build must be SHA-256')
 if not isinstance(evidence,list): raise ValueError('evidence must be a list')
 results=[]
 for row in specification():
  states={}
  for stage in row['required']:
   matches=[x for x in evidence if isinstance(x,dict) and x.get('id')==row['id'] and x.get('stage')==stage and x.get('build')==build]
   valid=[x for x in matches if isinstance(x.get('artifact_sha256'),str) and re.fullmatch(r'[0-9a-f]{64}',x['artifact_sha256']) and isinstance(x.get('environment'),str) and x['environment'].strip()]
   states[stage]='pass' if len(matches)==1 and len(valid)==1 and valid[0].get('result')=='pass' else 'blocked'
  results.append({**row,'stages':states,'result':'evidence_recorded' if all(s=='pass' for s in states.values()) else 'blocked'})
 return {'build':build,'cases':results,'evidence_complete':all(x['result']=='evidence_recorded' for x in results),'production_qualified':False,'note':'Ledger completeness is not proof of authenticity, universal mitigation or release approval. Independent evidence review and signing are separate.'}

# Small transparent Naive Bayes classifier for triage only. No executable outputs.
TOKEN=re.compile(r'[a-z][a-z0-9]{1,35}')
def tokens(s):return TOKEN.findall(s.lower())
class Triage:
 def __init__(self, examples):
  self.docs=Counter(); self.words=defaultdict(Counter); self.vocab=set()
  for label,description in examples:
   if label not in {x[0] for x in CATALOG}: raise ValueError('unknown family')
   t=tokens(description); self.docs[label]+=1;self.words[label].update(t);self.vocab.update(t)
  if len(self.docs)<2 or not self.vocab: raise ValueError('need multiple nonempty labels')
 def suggest(self, text):
  counts=Counter(t for t in tokens(text[:4096]) if t in self.vocab)
  if not counts:return []
  scores={}
  for label,n in self.docs.items():
   w=self.words[label]; denom=sum(w.values())+len(self.vocab)
   scores[label]=math.log(n/sum(self.docs.values()))+sum(c*math.log((w[t]+1)/denom) for t,c in counts.items())
  peak=max(scores.values()); norm=sum(math.exp(s-peak) for s in scores.values())
  return [{'family':k,'relative_score':round(math.exp(v-peak)/norm,6),'status':'review_required'} for k,v in sorted(scores.items(),key=lambda x:(-x[1],x[0]))[:3]]

def default_triage():return Triage([(ident,name+' '+layer+' '+response) for ident,name,layer,keys,response in CATALOG])

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ledger',type=Path);p.add_argument('--build');p.add_argument('--triage');a=p.parse_args()
 if a.triage is not None: output={'suggestions':default_triage().suggest(a.triage),'note':'Unvalidated heuristic; not an applicability or mitigation decision.'}
 elif a.ledger: output=evaluate(json.loads(a.ledger.read_text()),a.build)
 else: output={'cases':specification()}
 print(json.dumps(output,indent=2));raise SystemExit(2 if a.ledger and not output['evidence_complete'] else 0)
