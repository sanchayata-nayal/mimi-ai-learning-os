"""Validate private learning records and create explicit, dated read-only views.

Uses the Python standard library. Never pushes to GitHub or marks study complete.
"""
from pathlib import Path
import argparse,csv,json,hashlib,datetime,os,tempfile,math

ROOT=Path(__file__).resolve().parents[1]
DIMENSIONS=('explain_predict','solve_trace','implement_debug','transfer')
STATES={'UNASSESSED','WITH_SUPPORT','INDEPENDENT','NEEDS_PRACTICE'}
TOPIC_FILES=('plans/selected-items.csv','plans/google-path.csv','resources/source-review.csv')
def rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def read_json(path):return json.loads(Path(path).read_text('utf-8'))
def write_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');stage=Path(f.name)
    os.replace(stage,path)
def event_list(root=ROOT):
    path=Path(root)/'progress/events.jsonl'
    return [json.loads(line) for line in path.read_text('utf-8').splitlines() if line.strip()]
def optional_rows(root, relative_path):
    path=root/relative_path
    return rows(path) if path.exists() else []

def latest_material(events, field):
    latest={}
    for event in events:
        if event['kind']!='material' or not event.get(field):continue
        key=event[field]
        if key not in latest or event['date']>=latest[key]['date']:
            latest[key]=event
    return latest

def validate(root=ROOT,events=None):
    root=Path(root);units=rows(root/'plans/learning-units.csv');resources=rows(root/'resources/catalog.csv');milestones=rows(root/'plans/milestones.csv')
    unit_map={u['unit_id']:u for u in units};resource_ids={r['resource_id'] for r in resources};ms={m['milestone_id']:m for m in milestones}
    media={x['item_id']:x for x in rows(root/'resources/media-items.csv')}
    selections=optional_rows(root,TOPIC_FILES[0]);selection_ids={x['item_id']:x for x in selections}
    google_rows=optional_rows(root,TOPIC_FILES[1]);google={x['resource_id']:x for x in google_rows}
    if len(selections)!=len(selection_ids) or len(google_rows)!=len(google):raise ValueError('Duplicate selected or Google item ID')
    if len(unit_map)!=len(units) or len(resource_ids)!=len(resources) or len(ms)!=len(milestones):raise ValueError('Duplicate catalogue ID')
    def visit(uid,stack,done):
        if uid in stack:raise ValueError('Cyclic prerequisite')
        if uid in done:return
        stack.add(uid)
        for dep in filter(None,unit_map[uid]['prerequisites'].split(';')):
            if dep not in unit_map:raise ValueError('Unknown prerequisite '+dep)
            visit(dep,stack,done)
        stack.remove(uid);done.add(uid)
    done=set()
    for u in units:
        if u['owner'] not in {f'LP{i:02}' for i in range(1,10)}:raise ValueError('Unknown unit owner')
        visit(u['unit_id'],set(),done)
        if u['primary_resource'] and u['primary_resource'] not in resource_ids:raise ValueError('Unknown primary source')
        if u['support_resource'] and u['support_resource'] not in resource_ids:raise ValueError('Unknown supporting source')
    for r in resources:
        if r['primary_home'] not in {f'LP{i:02}' for i in range(1,10)} or r['canonical_resource'] not in resource_ids:raise ValueError('Unknown resource home or alias')
    # Resource selection can change without altering the learner's milestone scope.
    practice_path=root/'plans/datacamp-practice.csv';route_path=root/'plans/learning-route.csv'
    if practice_path.exists():
        practice=rows(practice_path)
        if len({p['resource_id'] for p in practice})!=len(practice):raise ValueError('Duplicate practice resource')
        for p in practice:
            if p['resource_id'] not in resource_ids:raise ValueError('Unknown practice resource')
            if not math.isfinite(float(p['listed_hours'])) or float(p['listed_hours'])<=0:raise ValueError('Invalid catalogue hours')
            if any(u not in unit_map for u in p['unit_ids'].split(';')):raise ValueError('Unknown practice unit')
    if route_path.exists():
        routes=rows(route_path);mapped=set()
        if len({r['order'] for r in routes})!=len(routes):raise ValueError('Duplicate route order')
        for r in routes:
            mapped.update(r['unit_ids'].split(';'))
            for rid in filter(None,(r['primary_resource_ids']+';'+r['practice_resource_ids']).split(';')):
                if rid not in resource_ids:raise ValueError('Unknown route resource')
            if any(rid.startswith('D') for rid in r['primary_resource_ids'].split(';')):raise ValueError('Practice cannot replace the main route')
        if mapped!=set(unit_map):raise ValueError('Learning route must cover every current unit')
        blocks={r.get('block_id'):set(r['unit_ids'].split(';')) for r in routes}
        for item in selections+google_rows:
            if item['resource_id'] not in resource_ids or item['unit_id'] not in blocks.get(item['block_id'],set()):
                raise ValueError('Unknown source or unit outside its topic block')
        for item in selections:
            original=media.get(item['item_id'])
            if original and original['resource_id']!=item['resource_id']:raise ValueError('Conflicting media ID')
        if google_rows and set(google)!={f'GD{i:02}' for i in range(1,9)}:raise ValueError('Google path must cover all eight courses')
    for c in rows(root/'plans/lecture-checkpoints.csv'):
        if c['status'] not in {'PROVISIONAL_AWAITING_LMS','DELIVERY_CONFIRMED','READY'}:raise ValueError('Unknown lecture-checkpoint state')
        if c['status']!='PROVISIONAL_AWAITING_LMS' and (not c['actual_delivered_topic'] or not c['actual_source_or_lms_date']):raise ValueError('Lecture delivery needs actual topic and source')
        if c['status']=='READY' and not c['learner_evidence']:raise ValueError('Lecture readiness needs learner evidence')
    for m in milestones:
        if m['unit_id'] not in unit_map:raise ValueError('Orphan milestone')
    runs=rows(root/'experiments/runs.csv');run_map={r['run_id']:r for r in runs}
    if len(run_map)!=len(runs):raise ValueError('Duplicate run ID')
    for r in runs:
        if r['result'] not in {'PASSED','FAILED','NOT_RUN','PROPOSED'}:raise ValueError('Invalid run result')
        if r['value'] and not math.isfinite(float(r['value'])):raise ValueError('Run metric must be finite numeric data')
    events=event_list(root) if events is None else events;seen=set()
    for e in events:
        for key in ['event_id','date','unit_id','scope_version','kind']:
            if not e.get(key):raise ValueError('Missing event field '+key)
        if e['event_id'] in seen:raise ValueError('Duplicate event ID')
        seen.add(e['event_id']);datetime.date.fromisoformat(e['date'])
        if e['unit_id'] not in unit_map:raise ValueError('Unknown unit')
        if e['scope_version']!=unit_map[e['unit_id']]['scope_version']:raise ValueError('Scope version mismatch; migrate explicitly')
        if e['kind']=='material':
            if e.get('state') not in {'OPENED','READ','WATCHED','PRACTISED','IN_PROGRESS','DEFERRED'}:raise ValueError('Invalid material state')
            if e.get('resource_id') not in resource_ids:raise ValueError('Unknown material resource')
            if e.get('item_id'):
                item=media.get(e['item_id']) or selection_ids.get(e['item_id'])
                if item is None or item['resource_id']!=e['resource_id']:raise ValueError('Unknown or mismatched study item')
            if 'provider_completed' in e:
                course=google.get(e['resource_id'])
                proof=e.get('provider_evidence')
                if (e['provider_completed'] is not True or e['state']!='PRACTISED' or not course or
                        e['unit_id']!=course['unit_id'] or not isinstance(proof,str) or not proof.strip()):
                    raise ValueError('Google completion needs its mapped unit and learner-supplied provider evidence')
            if e.get('completed_milestones') or e.get('skills'):raise ValueError('Material activity cannot certify skill or coverage')
        elif e['kind']=='assessment':
            if e.get('result') not in {'PASSED','FAILED','PROPOSED'}:raise ValueError('Invalid assessment result')
            if e.get('evidence_basis') not in {'LEARNER_REPORTED','OBSERVED_ATTEMPT'}:raise ValueError('Record who supplied the evidence')
            if e.get('evidence_type') not in {'CONCEPTUAL','TRACE','CODE_RUN'}:raise ValueError('Record evidence type')
            if e['result']=='PASSED' and e.get('evidence_type')=='CODE_RUN':
                run=run_map.get(e.get('run_id'))
                if not run or run['result']!='PASSED' or not run['environment'] or not run['configuration'] or not run['evidence_path']:raise ValueError('Code assessment needs a successful recorded run with environment, configuration and evidence')
            proof=e.get('evidence_path','')
            if e['result']!='PROPOSED':
                if not proof:raise ValueError('Actual assessment needs an evidence path')
                if not proof.startswith('https://'):
                    p=(root/proof).resolve()
                    if not p.is_relative_to(root.resolve()) or not p.is_file():raise ValueError('Evidence file is absent or outside the repository')
            for mid in e.get('completed_milestones',[]):
                if mid not in ms or ms[mid]['unit_id']!=e['unit_id']:raise ValueError('Milestone does not belong to this unit')
            for mid in e.get('retest_milestones',[]):
                if mid not in ms or ms[mid]['unit_id']!=e['unit_id']:raise ValueError('Retest milestone does not belong to this unit')
            for dimension,state in e.get('skills',{}).items():
                if dimension not in DIMENSIONS or state not in STATES:raise ValueError('Invalid skill dimension/state')
                if dimension=='implement_debug' and state in {'WITH_SUPPORT','INDEPENDENT'} and e.get('evidence_type')!='CODE_RUN':raise ValueError('Implementation skill needs an actual code run')
                if state=='INDEPENDENT' and not(e['result']=='PASSED' and e.get('help_used')=='INDEPENDENT' and e.get('independent_transfer') is True):raise ValueError('Independent skill needs a passed independent transfer attempt')
            if e['result']!='PASSED' and (e.get('completed_milestones') or any(v=='INDEPENDENT' for v in e.get('skills',{}).values())):raise ValueError('Failed/unrun work cannot complete a milestone')
        else:raise ValueError('Unknown event kind')
    return units,milestones,events
def summarise(root=ROOT,events=None):
    root=Path(root);units,milestones,events=validate(root,events);state={u['unit_id']:{'unit_id':u['unit_id'],'owner':u['owner'],'title':u['title'],'scope_version':u['scope_version'],'activation':u['activation'],'milestones_total':sum(m['unit_id']==u['unit_id'] for m in milestones),'completed_ids':set(),'skills':{k:'UNASSESSED' for k in DIMENSIONS},'last_date':'','evidence_path':'','evidence_basis':'','material_state':'NOT_ASSIGNED'} for u in units}
    for e in sorted(enumerate(events),key=lambda p:(p[1]['date'],p[0])):
        e=e[1];s=state[e['unit_id']]
        if e['kind']=='material':s['material_state']=e['state'];continue
        if e['result']=='PROPOSED':continue
        s.update(last_date=e['date'],evidence_path=e['evidence_path'],evidence_basis=e['evidence_basis'])
        s['completed_ids'].update(e.get('completed_milestones',[]))
        s['skills'].update(e.get('skills',{}))
        if e['result']=='FAILED':
            # A failed reassessment does not keep that criterion marked passed.
            for mid in e.get('retest_milestones',[]):s['completed_ids'].discard(mid)
    result=[]
    for s in state.values():
        s['milestones_complete']=len(s.pop('completed_ids'));s['coverage']=s['milestones_complete']/s['milestones_total'] if s['milestones_total'] else None
        result.append(s)
    digest=hashlib.sha256()
    for rel in ['resources/catalog.csv','plans/learning-units.csv','plans/milestones.csv','progress/events.jsonl','resources/media-items.csv','plans/lecture-checkpoints.csv','experiments/runs.csv','plans/long-term-path.csv']:
        digest.update((root/rel).read_bytes())
    for rel in ['plans/datacamp-practice.csv','plans/learning-route.csv','plans/start-plan.json','plans/study-schedule.csv','plans/november-daily.csv','plans/assessments.csv','docs/Source Priority and Practice.md',*TOPIC_FILES]:
        if (root/rel).exists():digest.update((root/rel).read_bytes())
    resource_view=rows(root/'resources/catalog.csv');media_view=rows(root/'resources/media-items.csv')
    for row in resource_view:
        found=[e for e in events if e['kind']=='material' and e['resource_id']==row['resource_id']]
        last=sorted(found,key=lambda e:e['date'])[-1] if found else {}
        row.update(last_activity=last.get('state','NOT_RECORDED'),last_item=last.get('item_id',''),last_date=last.get('date',''))
    for row in media_view:
        found=[e for e in events if e['kind']=='material' and e.get('item_id')==row['item_id']]
        last=sorted(found,key=lambda e:e['date'])[-1] if found else {}
        row.update(study_state=last.get('state','NOT_ASSIGNED'),last_date=last.get('date',''),stopping_point=last.get('notes',''))
    practice=rows(root/'plans/datacamp-practice.csv') if (root/'plans/datacamp-practice.csv').exists() else []
    for p in practice:
        r=next(r for r in resource_view if r['resource_id']==p['resource_id'])
        p.update(study_state=r['last_activity'],last_item=r['last_item'],last_date=r['last_date'])
    selected=optional_rows(root,TOPIC_FILES[0]);google=optional_rows(root,TOPIC_FILES[1])
    item_activity=latest_material(events,'item_id');course_activity=latest_material(events,'resource_id')
    completions=latest_material([e for e in events if e.get('provider_completed') is True],'resource_id')
    for item in selected:
        event=item_activity.get(item['item_id'],{})
        item.update(state=event.get('state','NOT_RECORDED'),stopping_point=event.get('notes',''),last_date=event.get('date',''))
    for course in google:
        event=completions.get(course['resource_id'],{});activity=course_activity.get(course['resource_id'],{})
        course.update(completion='REPORTED_COMPLETE' if event else 'NOT_RECORDED',last_activity=activity.get('state','NOT_RECORDED'),
                      completed_on=event.get('date',''),evidence=event.get('provider_evidence',''))
    return {'refreshed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_revision':digest.hexdigest(),'event_count':len(events),'units':result,'unit_definitions':units,'runs':rows(root/'experiments/runs.csv'),'lecture_checkpoints':rows(root/'plans/lecture-checkpoints.csv'),'resources':resource_view,'media_items':media_view,'datacamp_practice':practice,'learning_route':optional_rows(root,'plans/learning-route.csv'),'selected_items':selected,'google_path':google,'source_review':optional_rows(root,TOPIC_FILES[2]),'start_plan':read_json(root/'plans/start-plan.json') if (root/'plans/start-plan.json').exists() else {}}
def refresh(root=ROOT):
    root=Path(root);data=summarise(root);write_json(root/'exports/dashboard-data.json',data)
    for owner in [f'LP{i:02}' for i in range(1,10)]:
        own=[u for u in data['units'] if u['owner']==owner]
        text=f'# {owner} progress snapshot\n\nAs of {data["refreshed_at"]}. Source revision: {data["source_revision"]}.\n\nThis is an explicit export, not live memory. No events means no demonstrated implementation progress. Material studied, coverage and skill evidence remain separate.\n\n| Unit | Topic | Coverage | Explain | Trace | Build/debug | Transfer |\n|---|---|---:|---|---|---|---|\n'
        for u in own:text+=f'| {u["unit_id"]} | {u["title"]} | {u["milestones_complete"]}/{u["milestones_total"]} ({u["coverage"]:.0%}) | '+' | '.join(u['skills'][k] for k in DIMENSIONS)+' |\n'
        if not own:text+='\nHQ reviews the consolidated queue; it does not award topic mastery.\n'
        p=root/f'exports/{owner} Progress Snapshot.md';p.write_text(text,encoding='utf-8')
    return data
def append(root,event):
    root=Path(root);events=event_list(root);validate(root,events+[event])
    with (root/'progress/events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['validate','refresh','add']);p.add_argument('event_file',nargs='?');p.add_argument('--root',type=Path,default=ROOT);a=p.parse_args()
    if a.command=='add':
        if not a.event_file:p.error('add needs a reviewed event JSON file')
        append(a.root,read_json(a.event_file));print('Event appended. Run refresh explicitly to update views.')
    elif a.command=='refresh':d=refresh(a.root);print(f'{len(d["units"])} units; {d["event_count"]} evidence events; source revision {d["source_revision"][:12]}')
    else:u,m,e=validate(a.root);print(f'Valid: {len(u)} units, {len(m)} milestones, {len(e)} events')
if __name__=='__main__':main()
