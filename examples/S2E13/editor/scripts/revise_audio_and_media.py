"""Stage edits against the latest CapCut-saved draft; never write the open native project."""
import json,shutil,hashlib,time
from pathlib import Path
O=Path(__file__).resolve().parents[1];E=O.parent
load=lambda p:json.loads(p.read_text())
m=load(O/'edit_manifest.json');native=Path(m['native_path']);stage=O/'revisions/r002';stage.mkdir(parents=True,exist_ok=True)
if (stage/'patch_plan.json').exists():raise SystemExit('Revision already staged.')
backup=stage/'baseline'
if not backup.exists():shutil.copytree(native,backup)
for n in ['edit_manifest.json','voiceover_guide.md','editor_review.md']:
 shutil.copy2(O/n,stage/n)
inv={a['asset_id']:a for a in load(E/'footage_inventory.json')['assets']}
paths={};media_moves=[]
for x in m['segments']:
 if x['source_path'].lower().endswith('.jpg'):
  old=Path(x['source_path']);target=E/'footage/3NOAB 2.13 Stafford catfish'/old.name
  if target.exists() and target.read_bytes()!=old.read_bytes():
   original=E/inv[x['asset_id']]['source_path']
   if original.suffix.lower() in ['.jpg','.jpeg'] and original.samefile(target):target=original
   else:raise ValueError('Conflicting destination JPEG; preserve it')
  else:shutil.copy2(old,target)
  paths[str(old)]=str(target);x['source_path']=str(target)
  if not any(y['new']==str(target) for y in media_moves):media_moves.append({'old':str(old),'new':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
# Prank end expands by 3.32 sec; move the closing later, retaining all other story timing.
prank=next(x for x in m['segments'] if x['asset_id']=='S2E13-A022' and x['source_start_seconds']==14.1)
old_end=prank['timeline_end_seconds'];delta=round(22.32-prank['source_end_seconds'],6)
byid={x['segment_id']:x for x in m['segments']}
for x in m['segments']:
 if x['timeline_start_seconds']>=old_end:
  x['timeline_start_seconds']=round(x['timeline_start_seconds']+delta,6);x['timeline_end_seconds']=round(x['timeline_end_seconds']+delta,6)
 if x is prank:
  x['source_end_seconds']=22.32;x['duration_seconds']=round(22.32-x['source_start_seconds'],6);x['timeline_end_seconds']=round(x['timeline_end_seconds']+delta,6)
 if x['asset_id']=='S2E13-A002' and x['source_start_seconds']==0:
  # A 25% first-cast claim would contradict the approved story. Use a later fish view instead.
  x['source_start_seconds']=3.0;x['source_end_seconds']=round(3+x['duration_seconds'],6)
 photo=inv[x['asset_id']]['type']!='video'
 x['volume']=0 if photo else 1 if x['asset_id']=='S2E13-A022' or x['volume']==1 else .25
 x['audio_boundary_status']='no_audio_still' if photo else 'original_audio_full_creator_review' if x['volume']==1 else 'original_audio_25_percent_under_planned_voiceover'
m['duration_seconds']=round(m['duration_seconds']+delta,6)
for b in m['beats']:
 if b['beat_id']=='B09':b['timeline_end_seconds']=round(b['timeline_end_seconds']+delta,6);b['original_audio_instruction']='A022 original sound at 100%, source 12.00–22.32s, including the requested ending; exact dialogue remains unverified.'
 if b['beat_id']=='B10':
  for k in ['timeline_start_seconds','timeline_end_seconds']:b[k]=round(b[k]+delta,6)
patches=[]
def replace_paths(v):
 if isinstance(v,str):return paths.get(v,v)
 if isinstance(v,list):return [replace_paths(x) for x in v]
 if isinstance(v,dict):return {k:replace_paths(x) for k,x in v.items()}
 return v
for p in [native/'draft_info.json',*native.glob('Timelines/*/draft_info.json'),native/'draft_meta_info.json']:
 raw=p.read_bytes();d=replace_paths(json.loads(raw))
 if 'tracks' in d:
  for tr in d['tracks']:
   for s in tr['segments']:
    x=byid[s['id']];s['volume']=x['volume'];s['last_nonzero_volume']=x['volume'] or 1
    s['source_timerange']={'start':round(x['source_start_seconds']*1e6),'duration':round(x['duration_seconds']*1e6)}
    s['target_timerange']={'start':round(x['timeline_start_seconds']*1e6),'duration':round(x['duration_seconds']*1e6)}
  d['duration']=round(m['duration_seconds']*1e6)
  materials={v['id']:v for v in d['materials']['videos']}
  t=0
  for tr in d['tracks']:
   for s in tr['segments']:
    assert s['target_timerange']['start']==t;t+=s['target_timerange']['duration'];mat=materials[s['material_id']]
    assert Path(mat['path']).exists()
    if mat['type']=='video':assert s['source_timerange']['start']+s['source_timerange']['duration']<=mat['duration']
  assert t==d['duration']
 else:d['tm_duration']=round(m['duration_seconds']*1e6);d['tm_draft_modified']=time.time_ns()//1000
 rel=p.relative_to(native);out=stage/'files'/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(d,ensure_ascii=False,indent=2))
 patches.append({'relative_path':str(rel),'baseline_sha256':hashlib.sha256(raw).hexdigest()})
# Test all active media now share exactly one source directory.
assert len({str(Path(x['source_path']).parent) for x in m['segments']})==1
m.update(status='revision_2_file_validated_install_pending',revision=2,native_registration='revision_pending',media_resolution_status='one_footage_folder_retry_not_yet_tested')
(stage/'edit_manifest.json').write_text(json.dumps(m,indent=2));(stage/'patch_plan.json').write_text(json.dumps({'native_path':str(native),'duration_seconds':m['duration_seconds'],'patches':patches,'media_moves':media_moves},indent=2))
print(json.dumps({'duration_seconds':m['duration_seconds'],'prank_source_end':prank['source_end_seconds'],'patches':len(patches),'jpegs_in_footage':len(media_moves),'audio_gains':sorted(set(x['volume'] for x in m['segments']))}))
