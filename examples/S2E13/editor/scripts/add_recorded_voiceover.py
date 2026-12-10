"""Stage native CapCut narration clips and picture timing from creator's actual recording."""
import json,copy,hashlib,shutil,uuid,time,re
from pathlib import Path
import av
O=Path(__file__).resolve().parents[1];E=O.parent;R=O/'revisions/r004';load=lambda p:json.loads(p.read_text())
m=load(O/'edit_manifest.json');native=Path(m['native_path']);shutil.copytree(native,R/'baseline')
for n in ['edit_manifest.json','voiceover_guide.md','editor_review.md']:shutil.copy2(O/n,R/('previous_'+n))
trans=load(R/'voiceover_transcript.json');original=Path(trans['source']);master=E/'footage/3NOAB 2.13 Stafford catfish/S2E13-VO - Recorded narration.m4a'
if master.exists():assert master.read_bytes()==original.read_bytes()
else:shutil.copy2(original,master)
uid=lambda:str(uuid.uuid4()).upper()
def q(t):return round(round(t*60)*1e6/60)
# Index groups inspected in the timestamped transcript, retaining the creator's improvisations.
groups=[(0,1),(2,6),(7,8),(9,9),(10,11),(12,13),(14,15),(16,18),(19,20),(21,23)]
cuts=[]
for b,(i,j) in zip(m['beats'],groups):
 segs=trans['segments'][i:j+1];start=q(max(0,segs[0]['start']-.14));end=q(min(trans['duration'],segs[-1]['end']+.18))
 cuts.append({'beat_id':b['beat_id'],'source_start_us':start,'duration_us':end-start,'transcript':' '.join(s['text'].strip() for s in segs),'gain':1.8})
# Reuse the creator's latest materials and transforms; change only coverage and timing.
source=load(native/'draft_info.json');old_byid={s['id']:s for t in source['tracks'] for s in t['segments']};bybeat={b['beat_id']:[x for x in m['segments'] if x['beat_id']==b['beat_id']] for b in m['beats']}
materials={x['id']:x for x in source['materials']['videos']};segments=[];vo_segments=[];new_manifest=[];beatmap=[];cursor=0

def add(beat,old,start_us,duration_us,volume,duplicate=False):
 global cursor
 s=copy.deepcopy(old_byid[old['segment_id']]);x=copy.deepcopy(old)
 if duplicate:s['id']=uid()
 s['source_timerange']={'start':start_us,'duration':duration_us};s['target_timerange']={'start':cursor,'duration':duration_us};s['volume']=volume;s['last_nonzero_volume']=volume or 1
 mat=materials[s['material_id']];assert Path(mat['path']).exists()
 if mat['type']=='photo':assert duration_us==1500000
 else:assert start_us+duration_us<=mat['duration'],(mat['path'],start_us,duration_us,mat['duration'])
 s['desc']=beat['beat_id']+' '+x['asset_id'];segments.append(s)
 x.update(segment_id=s['id'],beat_id=beat['beat_id'],decision_ids=beat['decision_ids'],source_start_seconds=start_us/1e6,source_end_seconds=(start_us+duration_us)/1e6,duration_seconds=duration_us/1e6,timeline_start_seconds=cursor/1e6,timeline_end_seconds=(cursor+duration_us)/1e6,volume=volume)
 new_manifest.append(x);cursor+=duration_us

for b,vo in zip(m['beats'],cuts):
 bid=b['beat_id'];xs=bybeat[bid];begin=cursor;dur=vo['duration_us']
 if bid=='B01':spec=[(xs[0],q(0),3000000,.25,False),(xs[1],0,dur-4800000,.25,False),(xs[2],3000000,1800000,.25,False)]
 elif bid=='B02':spec=[(xs[0],0,7000000,.25,False),(xs[1],0,1500000,0,False),(xs[2],6000000,dur-8500000,.25,False)]
 elif bid=='B03':spec=[(xs[0],0,dur,.25,False)]
 elif bid=='B04':spec=[(xs[0],3000000,dur,.25,False),(xs[1],q(xs[1]['source_start_seconds']),q(xs[1]['duration_seconds']),1,False)]
 elif bid=='B05':spec=[(xs[0],3000000,3000000,.25,False),(xs[1],18000000,dur-4500000,.25,False),(xs[2],0,1500000,0,False)]
 elif bid=='B06':spec=[(xs[0],3000000,dur-1500000,.25,False),(xs[1],0,1500000,0,False),(xs[2],q(xs[2]['source_start_seconds']),q(xs[2]['duration_seconds']),1,False)]
 elif bid=='B07':spec=[(xs[0],0,1500000,0,False),(bybeat['B06'][0],3000000,dur-3000000,.25,True),(xs[1],0,1500000,0,False)]
 elif bid=='B08':spec=[(xs[0],0,dur-1500000,.25,False),(xs[1],0,1500000,0,False)]
 elif bid=='B09':
  lead=dur-1500000
  spec=[(xs[0],0,1500000,0,False),(xs[1],12000000-lead,lead,.25,True),(xs[1],q(xs[1]['source_start_seconds']),q(xs[1]['duration_seconds']),1,False),(xs[2],q(xs[2]['source_start_seconds']),q(xs[2]['duration_seconds']),1,False)]
 else:spec=[(xs[0],0,dur-1500000,.25,False),(xs[1],0,1500000,0,False)]
 for old,st,length,gain,dupe in spec:
  assert length>0;add(b,old,st,length,gain,dupe)
 vo.update(timeline_start_us=begin,timeline_end_us=begin+dur)
 # Audio schema follows the open-source pyCapCut serializer; no third-party package installed.
 mid=uid();source['materials']['audios'].append({'app_id':0,'category_id':'','category_name':'local','check_flag':3,'copyright_limit_type':'none','duration':round(trans['duration']*1e6),'effect_id':'','formula_id':'','id':mid,'local_material_id':mid,'music_id':mid,'name':bid+' - '+b['title']+' - Narration','path':str(master),'source_platform':0,'type':'extract_music','wave_points':[]})
 a=copy.deepcopy(next(iter(old_byid.values())));a.update(id=uid(),material_id=mid,clip=None,hdr_settings=None,extra_material_refs=[],common_keyframes=[],keyframe_refs=[],source_timerange={'start':vo['source_start_us'],'duration':dur},target_timerange={'start':begin,'duration':dur},volume=vo['gain'],last_nonzero_volume=vo['gain'],desc=bid+' creator narration',render_index=0,track_render_index=1)
 vo_segments.append(a);vo.update(segment_id=a['id'],material_id=mid,source_path=str(master))
 beatmap.append({**b,'timeline_start_seconds':begin/1e6,'timeline_end_seconds':cursor/1e6,'recorded_transcript':vo['transcript'],'narration_end_seconds':(begin+dur)/1e6})
source['tracks'][0]['segments']=segments
track=copy.deepcopy(source['tracks'][0]);track.update(id=uid(),type='audio',name='S2E13 creator voiceover — 10 editable sections',is_default_name=False,segments=vo_segments);source['tracks'].append(track);source['duration']=cursor
# Check timing, complete coverage, audio separation and source bounds.
assert len(vo_segments)==10;assert sum(materials[s['material_id']]['type']=='photo' for s in segments)==8
for a in vo_segments:
 assert a['source_timerange']['start']+a['source_timerange']['duration']<=round(trans['duration']*1e6)
 a0=a['target_timerange']['start'];a1=a0+a['target_timerange']['duration']
 for s in segments:
  if s['volume']==1:assert min(a1,s['target_timerange']['start']+s['target_timerange']['duration'])<=max(a0,s['target_timerange']['start'])
assert cursor<=180000000
patches=[]
for p in [native/'draft_info.json',*native.glob('Timelines/*/draft_info.json')]:
 raw=p.read_bytes();current=json.loads(raw)
 assert current['tracks']==load(native/'draft_info.json')['tracks'],'Divergent native timeline copies'
 current['tracks']=copy.deepcopy(source['tracks']);current['materials']=copy.deepcopy(source['materials']);current['duration']=cursor
 rel=p.relative_to(native);out=R/'files'/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(current,ensure_ascii=False,indent=2));patches.append({'relative_path':str(rel),'baseline_sha256':hashlib.sha256(raw).hexdigest()})
p=native/'draft_meta_info.json';raw=p.read_bytes();meta=json.loads(raw);meta['tm_duration']=cursor;meta['tm_draft_modified']=time.time_ns()//1000
# Register the master narration in the existing local-media bin.
group=next(x for x in meta['draft_materials'] if x['type']==0)
if not any(x.get('file_Path')==str(master) for x in group['value']):
 item=copy.deepcopy(next(x for x in group['value'] if x.get('file_Path')));item.update(id=uid(),file_Path=str(master),extra_info=master.name,metetype='audio',duration=round(trans['duration']*1e6),width=0,height=0);item['roughcut_time_range']={'start':0,'duration':item['duration']};group['value'].append(item)
(R/'files/draft_meta_info.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));patches.append({'relative_path':'draft_meta_info.json','baseline_sha256':hashlib.sha256(raw).hexdigest()})
m.update(revision=4,status='revision_4_staged',duration_seconds=cursor/1e6,segments=new_manifest,beats=beatmap,segment_count=len(segments),narration_clips=cuts,narration_recorded=True,narration_fit_flags=[],native_registration='revision_4_pending',narration_source_sha256=hashlib.sha256(original.read_bytes()).hexdigest());m['media_count']=len({x['source_path'] for x in new_manifest})+1
(R/'edit_manifest.json').write_text(json.dumps(m,indent=2));(R/'patch_plan.json').write_text(json.dumps({'native_path':str(native),'duration_seconds':cursor/1e6,'patches':patches},indent=2))
def stamp(t):return f'{int(t)//60:02}:{t%60:05.2f}'
g=['# S2E13 narration placement guide — revision 4','',f'Actual recorded narration is placed in ten independently editable timeline sections. Picture runtime: {stamp(cursor/1e6)}. Every photo is 1.5 seconds. Narration uses the original recording at natural speed, with section pauses removed and short breathing margins retained.','', 'This is now a placement/review guide rather than a script to rerecord. Transcript text is machine-generated; verify wording before captions. Original source audio remains 25% under narration, with original-audio moments and the full included prank at 100%. Narration gain is 180% (+5.1 dB) to lift the quiet recording; final perceived balance needs your playback review.','']
for b,vo in zip(beatmap,cuts):
 g += [f"## {b['beat_id']} — {b['title']} ({stamp(b['timeline_start_seconds'])}–{stamp(b['timeline_end_seconds'])})",'',f"Narration: {stamp(vo['timeline_start_us']/1e6)}–{stamp(vo['timeline_end_us']/1e6)}; recording source {vo['source_start_us']/1e6:.2f}–{(vo['source_start_us']+vo['duration_us'])/1e6:.2f}s.",'',vo['transcript'],'']
 for x in new_manifest:
  if x['beat_id']==b['beat_id'] and x['volume']==1:g += [f"Original audio only: {stamp(x['timeline_start_seconds'])}–{stamp(x['timeline_end_seconds'])}, {x['asset_id']} source {x['source_start_seconds']:.2f}–{x['source_end_seconds']:.2f}s.",'']
(O/'revisions/r004/voiceover_guide.md').write_text('\n'.join(g)+'\n')
(R/'editor_review.md').write_text('''# Revision 4 — recorded voiceover

Ten non-destructive audio sections reference one copied master recording in the footage folder; the original Voice Memos export is unchanged. No repeated take was obvious in the machine transcript. All within-section wording and natural pauses were retained; long between-section pauses were removed. No time stretching, synthetic speech or final captions added.

All eight photos remain exactly 1.5 seconds. Video coverage adjusts to actual narration. Added a brief fish-deck shot to cover the live-well narration and extended the lead-in of A022 beneath the home introduction. Original chair and “let’s go” inserts and the complete included prank are protected from narration overlap.

Review: narration/ambient balance; cut starts/ends for breaths; B08 machine text “it didn’t go far” versus intended “I”; B09 “practiced cutting it” is retained from the new recording, rather than replacing it with the old script. The transcription is not verified listening. No new caption claim is made.

The newly introduced master audio may require CapCut’s Link media authorization. Select S2E13-VO - Recorded narration.m4a in the same footage folder if prompted. Existing media paths and imported identities are preserved.

Audio material/segment serialization reference: https://github.com/GuanYixuan/pyCapCut/blob/main/pycapcut/local_materials.py and audio_segment.py. No external writer was installed.
''')
print(json.dumps({'runtime_seconds':cursor/1e6,'picture_segments':len(segments),'narration_clips':len(vo_segments),'photos':8,'no_narration_over_original_moments':True}))
