"""Stage ripple trimming of still photos against latest saved native timeline."""
import json,hashlib,shutil,time,re
from pathlib import Path
O=Path(__file__).resolve().parents[1];R=O/'revisions/r003';R.mkdir(parents=True,exist_ok=False)
load=lambda p:json.loads(p.read_text())
m=load(O/'edit_manifest.json');native=Path(m['native_path']);shutil.copytree(native,R/'baseline')
for n in ['edit_manifest.json','voiceover_guide.md','editor_review.md']:shutil.copy2(O/n,R/('previous_'+n))
patches=[];newsegments={};shortened=[];total=None
for p in [native/'draft_info.json',*native.glob('Timelines/*/draft_info.json')]:
 raw=p.read_bytes();d=json.loads(raw);materials={v['id']:v for v in d['materials']['videos']};assert len(d['tracks'])==1,'Need multi-track ripple handling'
 cursor=0
 for s in d['tracks'][0]['segments']:
  before=s['target_timerange']['duration'];photo=materials[s['material_id']]['type']=='photo'
  if photo:
   s['target_timerange']['duration']=1500000;s['source_timerange']['duration']=1500000
   if p==native/'draft_info.json':shortened.append({'segment_id':s['id'],'previous_seconds':before/1e6,'new_seconds':1.5})
  s['target_timerange']['start']=cursor;cursor+=s['target_timerange']['duration']
  if p==native/'draft_info.json':newsegments[s['id']]=s
 d['duration']=cursor
 if total is None:total=cursor
 assert total==cursor
 rel=p.relative_to(native);out=R/'files'/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(d,ensure_ascii=False,indent=2));patches.append({'relative_path':str(rel),'baseline_sha256':hashlib.sha256(raw).hexdigest()})
p=native/'draft_meta_info.json';raw=p.read_bytes();meta=json.loads(raw);meta['tm_duration']=total;meta['tm_draft_modified']=time.time_ns()//1000
(R/'files/draft_meta_info.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));patches.append({'relative_path':'draft_meta_info.json','baseline_sha256':hashlib.sha256(raw).hexdigest()})
for x in m['segments']:
 s=newsegments[x['segment_id']];x['duration_seconds']=s['target_timerange']['duration']/1e6;x['timeline_start_seconds']=s['target_timerange']['start']/1e6;x['timeline_end_seconds']=(s['target_timerange']['start']+s['target_timerange']['duration'])/1e6;x['source_start_seconds']=s['source_timerange']['start']/1e6;x['source_end_seconds']=(s['source_timerange']['start']+s['source_timerange']['duration'])/1e6
for b in m['beats']:
 xs=[x for x in m['segments'] if x['beat_id']==b['beat_id']];b['timeline_start_seconds']=min(x['timeline_start_seconds'] for x in xs);b['timeline_end_seconds']=max(x['timeline_end_seconds'] for x in xs)
m.update(duration_seconds=total/1e6,revision=3,status='revision_3_staged',native_registration='revision_3_pending');m['future_style']={'default_still_duration_seconds':1.5,'apply_to_current_timeline':True}
(R/'edit_manifest.json').write_text(json.dumps(m,indent=2));(R/'patch_plan.json').write_text(json.dumps({'native_path':str(native),'duration_seconds':total/1e6,'patches':patches,'shortened_photos':shortened},indent=2))
def stamp(t):return f'{int(t)//60:02}:{t%60:05.2f}'
g=['# S2E13 voiceover guide — revision 3','',f"Picture timeline: **{stamp(total/1e6)}**. Every still photo is 1.5 seconds. Timestamps below match the ripple-trimmed saved project. Narration is not recorded yet.",'','Original video remains at 25% beneath planned narration; the original-audio inserts and entire included prank remain at 100%.','', '## Recording and timing','', 'These are picture/story-beat ranges, not a claim that the approved wording fits each range. Shortening photos removed narration space. Record naturally rather than speeding up to force a fit; use the notes below to identify sections that need more video coverage or shorter wording after recording. The approved script has not been rewritten.','']
flags=[]
for b in m['beats']:
 xs=[x for x in m['segments'] if x['beat_id']==b['beat_id']];available=sum(x['duration_seconds'] for x in xs if x['volume']!=1);estimate=len(b['voiceover'].split())/145*60
 g += [f"## {b['beat_id']} — {b['title']} ({stamp(b['timeline_start_seconds'])}–{stamp(b['timeline_end_seconds'])})",'',b['voiceover'],'']
 if estimate>available+1:
  note=f"Timing check: {available:.2f}s of picture outside full-volume inserts, versus roughly {estimate:.1f}s of narration at 145 words/minute. This section needs adjusted coverage or wording; do not rush the recording."
  flags.append({'beat_id':b['beat_id'],'available_narration_seconds':round(available,2),'estimated_narration_seconds':round(estimate,1)});g += ['**'+note+'**','']
 for x in xs:
  if x['volume']==1:g += [f"Leave {stamp(x['timeline_start_seconds'])}–{stamp(x['timeline_end_seconds'])} clear for original sound ({x['asset_id']}, source {x['source_start_seconds']:.2f}–{x['source_end_seconds']:.2f}s).",'']
(R/'voiceover_guide.md').write_text('\n'.join(g)+'\n')
(R/'editor_review.md').write_text('# Revision 3 — shorter stills\n\nEight still-photo placements are exactly 1.5 seconds; following clips and the closing ripple earlier. Audio gain, video source windows, portrait framing, media paths and the full prank ending are preserved. The approved script is unchanged.\n\nNarration pacing needs review: the shorter picture timeline leaves too little space for several approved passages, especially the live-well section and the home introduction before the prank. See voiceover_guide.md for exact current ranges and pacing flags. No narration was sped up or fabricated.\n')
m['narration_fit_flags']=flags;(R/'edit_manifest.json').write_text(json.dumps(m,indent=2))
print(json.dumps({'new_duration_seconds':total/1e6,'photo_placements':len(shortened),'pacing_flags':flags}))
