# SPDX-License-Identifier: MIT
"""BuildEvidence | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
Input [Android build fingerprint, observations]. Each observation is [fingerprint, stage, boolean outcome]. Summarize supplied records for that exact build. Missing, conflicting and failed observations remain separate."""
import json,sys

def solve(x):

 build,rows=x
 if type(build)!=str or not build.strip() or type(rows)!=list:raise ValueError
 d={k:set() for k in ['synthetic','emulator','device']}
 for f,s,v in rows:
  if type(v)!=bool or type(f)!=str or s not in d:raise ValueError
  if f==build:d[s].add(v)
 return {k:'missing' if not v else 'conflict' if len(v)>1 else 'pass' if True in v else 'fail' for k,v in d.items()}

if __name__=='__main__':
 print('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TryHardToxin',file=sys.stderr)
 try:print(json.dumps(solve(json.load(sys.stdin)),allow_nan=False))
 except (KeyError,IndexError,ValueError,TypeError,OverflowError):sys.exit("Invalid input")
