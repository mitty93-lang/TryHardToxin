"""Compare saved CI job and step inventories without running the workflow."""
import argparse
import json
from pathlib import Path

MAX_BYTES = 2_000_000
STATUSES = {'completed'}
CONCLUSIONS = {'success','failure','cancelled','skipped','neutral','timed_out','action_required','stale','startup_failure'}


def read(path):
    with path.open('rb') as f:
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError('saved job data exceeds byte limit')
    return json.loads(raw)


def identifier(n):
    return type(n) is int and 0<n<2**63


def label(s):
    return isinstance(s,str) and 0<len(s)<=300 and s==s.strip() and s.isprintable()


def completed(row):
    return isinstance(row, dict) and row.get('status') in STATUSES and row.get('conclusion') in CONCLUSIONS


def inventory(doc, expected, attempt):
    if not identifier(expected) or not identifier(attempt) or not isinstance(doc,dict):
        raise ValueError('invalid run or attempt identifiers')
    rows=doc.get('jobs')
    if not isinstance(rows,list) or not 1<=len(rows)<=100 or ('total_count' in doc and doc['total_count']!=len(rows)):
        raise ValueError('empty, incomplete, or excessive job inventory')
    jobs, ids={},set()
    for job in rows:
        if not completed(job) or not identifier(job.get('id')) or job['id'] in ids or job.get('run_id')!=expected or job.get('run_attempt',attempt)!=attempt:
            raise ValueError('foreign, duplicate, or nonterminal job')
        name=job.get('name')
        if not label(name) or name in jobs:
            raise ValueError('missing or duplicate job name')
        steps=job.get('steps')
        if not isinstance(steps,list) or not 1<=len(steps)<=250:
            raise ValueError('invalid step list')
        record={}
        for step in steps:
            if not completed(step) or not label(step.get('name')) or not identifier(step.get('number')) or step['number'] in record:
                raise ValueError('duplicate, invalid, or nonterminal step')
            record[step['number']]=[step['name'],step['conclusion']]
        ids.add(job['id'])
        jobs[name]={'job_result':job['conclusion'],'steps':record}
    return jobs


def compare(prior,curr):
    changes={}
    for name in sorted(prior.keys() & curr.keys()):
        a,b=prior[name],curr[name]
        old,new=a['steps'],b['steps']
        added,missing=sorted(new.keys()-old.keys()),sorted(old.keys()-new.keys())
        edited=[{'step_number':k,'previous':old[k],'current':new[k]}
                for k in sorted(old.keys() & new.keys()) if old[k]!=new[k]]
        job_changed=a['job_result']!=b['job_result']
        if added or missing or edited or job_changed:
            changes[name]={'added_steps':added,'missing_steps':missing,'changed_steps':edited,
                           'previous_job_result':a['job_result'],'current_job_result':b['job_result']}
    missing,added=sorted(prior.keys()-curr.keys()),sorted(curr.keys()-prior.keys())
    return {'matched_job_names':len(prior.keys() & curr.keys()),'baseline_steps':sum(len(x['steps']) for x in prior.values()),
            'current_steps':sum(len(x['steps']) for x in curr.values()),'missing_jobs':missing,
            'added_jobs':added,'changed_jobs':changes,'parity':not (missing or added or changes)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('prior',type=Path)
    p.add_argument('current',type=Path)
    p.add_argument('--prior-run',type=int,required=True)
    p.add_argument('--current-run',type=int,required=True)
    p.add_argument('--prior-attempt',type=int,default=1,help='assumed for metadata without run_attempt')
    p.add_argument('--current-attempt',type=int,default=1,help='assumed for metadata without run_attempt')
    a=p.parse_args()
    try:
        z=compare(inventory(read(a.prior),a.prior_run,a.prior_attempt),
                  inventory(read(a.current),a.current_run,a.current_attempt))
    except (OSError,ValueError,TypeError,RecursionError) as exc:
        p.exit(2,f'Workflow step comparison unavailable: {exc}\n')
    print(json.dumps(z,indent=2,sort_keys=True))
    return int(not z['parity'])


if __name__=='__main__':
    raise SystemExit(main())
