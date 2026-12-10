"""Stage S2E13's approved story as an editable native CapCut 9.9 rough cut."""
import copy,json,time,uuid,hashlib
from pathlib import Path
import os
import av,pillow_heif
from PIL import Image,ImageOps
pillow_heif.register_heif_opener()
E=Path(__file__).resolve().parents[2];O=E/'editor'
ROOT=Path(os.environ.get('CAPCUT_DRAFTS_DIR', str(Path.home() / 'Movies/CapCut/User Data/Projects/com.lveditor.draft')))
NAME='NeuroEdit S2E13 - Hope Springs Rough Cut v1';DEST=ROOT/NAME;STAGE=O/'desktop_episode'/NAME
if STAGE.exists():raise SystemExit('Staged revision exists; do not overwrite.')
def uid():return str(uuid.uuid4()).upper()
def load(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2))
# Archive the earlier test handoff before replacing the active episode handoff.
archive=O/'desktop_test/handoff';archive.mkdir(parents=True,exist_ok=True)
for name in ['edit_manifest.json','voiceover_guide.md','editor_review.md']:
 p=O/name
 if p.exists() and not (archive/name).exists():(archive/name).write_bytes(p.read_bytes())
STAGE.mkdir(parents=True)
blank=load(ROOT/'1202/draft_info.json');example=load(ROOT/'1202 (1)/draft_info.json');observed_meta=load(ROOT/'1202 (1)/draft_meta_info.json');meta=load(ROOT/'1202/draft_meta_info.json');root=load(ROOT/'root_meta_info.json')
assets={a['asset_id']:a for a in load(E/'footage_inventory.json')['assets']};board=load(E/'storyboard.json')
# (asset number, source start seconds, timeline duration seconds, original gain).
# Provisional timings cover the approved narration; no generated voice or final captions.
selections={
 'B01':[(5,0,3.5,0),(8,0,3,0),(2,0,1.8,0)],
 'B02':[(7,0,8.5,0),(9,0,4,0),(5,6,3.6,0)],
 'B03':[(20,0,9.1,0)],
 'B04':[(8,3,6.8,0),(1,20.55,3.8,1)],
 'B05':[(11,3,4,0),(1,18,2.6,0),(17,0,4.2,0)],
 'B06':[(2,0,6,0),(19,0,4.35,0),(2,1.90,1.05,1)],
 'B07':[(17,0,5.4,0),(13,0,4.5,0)],
 'B08':[(14,0,8.5,0),(9,0,6.8,0)],
 'B09':[(23,0,8.3,0),(22,12,2.1,0),(22,14.1,4.9,1)],
 'B10':[(14,0,7,0),(9,0,4.6,0)]}
material_template=example['materials']['videos'][0];segment_template=example['tracks'][0]['segments'][0]
extra_templates={m['id']:(k,m) for k,vs in example['materials'].items() if isinstance(vs,list) for m in vs if isinstance(m,dict) and 'id' in m}
bin_template=next(x for g in observed_meta['draft_materials'] for x in g['value'] if x.get('metetype')=='video')
d=copy.deepcopy(blank);d.update(id=uid(),name=NAME,path=str(DEST),fps=60,canvas_config={'background':None,'height':2560,'width':1440,'ratio':'9:16'})
d['materials']={k:[] if isinstance(v,list) else copy.deepcopy(v) for k,v in blank['materials'].items()}
track=copy.deepcopy(example['tracks'][0]);track.update(id=uid(),name='S2E13 picture and selected original audio',is_default_name=False,segments=[])
manifest=[];beats=[];cursor=0;cache={};imports=[];now=time.time_ns()//1000
for beat in board['beats']:
 bid=beat['beat_id'];begin=cursor
 for num,start,duration,gain in selections[bid]:
  aid=f'S2E13-A{num:03}';a=assets[aid];original=E/a['source_path'];assert original.is_file()
  assert aid not in board['excluded_asset_ids']
  if aid not in cache:
   assert hashlib.sha256(original.read_bytes()).hexdigest()==a['sha256'],f'Original changed: {aid}'
   photo=a['type']!='video';src=original;rot=0
   if photo:
    src=O/'media'/f"{aid} - {a['label']}.jpg";src.parent.mkdir(exist_ok=True)
    im=ImageOps.exif_transpose(Image.open(original)).convert('RGB');w,h=im.size;im.save(src,quality=96)
    source_duration=10800000000
   else:
    with av.open(str(src)) as c:
     f=next(c.decode(c.streams.video[0]));rot=f.rotation;w,h=f.width,f.height
     if abs(rot)%180==90:w,h=h,w
     source_duration=round(float(c.duration or 0)) if c.duration else round(a['duration_seconds']*1e6)
    assert source_duration>0
   m=copy.deepcopy(material_template);m.update(id=uid(),path=str(src),material_name=src.name,width=w,height=h,duration=source_duration,type='photo' if photo else 'video',has_audio=False if photo else a.get('has_audio',True),material_id='',local_material_id='',local_id='')
   d['materials']['videos'].append(m)
   item=copy.deepcopy(bin_template);item.update(id=uid(),file_Path=str(src),extra_info=src.name,metetype='photo' if photo else 'video',duration=0 if photo else source_duration,width=w,height=h,create_time=now//1000000,import_time=now//1000000,import_time_ms=now)
   item['roughcut_time_range']={'start':0,'duration':item['duration']};imports.append(item)
   cache[aid]={'material':m,'photo':photo,'rotation':rot,'original':str(original),'sha256':a['sha256']}
  info=cache[aid];m=info['material'];sd=round(duration*1e6);ss=round(start*1e6)
  if not info['photo']:assert ss+sd<=m['duration'],(aid,start,duration,m['duration'])
  s=copy.deepcopy(segment_template);s.update(id=uid(),material_id=m['id'],extra_material_refs=[],source_timerange={'start':ss,'duration':sd},target_timerange={'start':cursor,'duration':sd},volume=gain,last_nonzero_volume=1.0,desc=f"{bid} {aid}")
  for old in segment_template['extra_material_refs']:
   k,t=extra_templates[old];t=copy.deepcopy(t);t['id']=uid();d['materials'].setdefault(k,[]).append(t);s['extra_material_refs'].append(t['id'])
  scale=max((m['width']/m['height'])/(9/16),(9/16)/(m['width']/m['height']))
  s['clip']['scale']={'x':scale,'y':scale};s['clip']['rotation']=0;s['clip']['transform']={'x':0.0,'y':0.0}
  track['segments'].append(s)
  manifest.append({'asset_id':aid,'source_path':m['path'],'original_path':info['original'],'original_sha256':info['sha256'],'source_start_seconds':start,'source_end_seconds':start+duration,'duration_seconds':duration,'timeline_start_seconds':cursor/1e6,'timeline_end_seconds':(cursor+sd)/1e6,'volume':gain,'segment_id':s['id'],'material_id':m['id'],'framing':'center fill; native source rotation retained','source_display_rotation_degrees':info['rotation'],'scale':scale,'beat_id':bid,'decision_ids':beat['decision_ids'],'audio_boundary_status':'creator_audition_pending' if gain else 'muted_for_future_voiceover'})
  cursor+=sd
 assert abs((cursor-begin)/1e6-beat['estimated_duration_seconds'])<.001
 beats.append({'beat_id':bid,'title':beat['title'],'timeline_start_seconds':begin/1e6,'timeline_end_seconds':cursor/1e6,'voiceover':beat['voiceover'],'original_audio_instruction':beat.get('original_audio_instruction'),'decision_ids':beat['decision_ids']})
d['tracks']=[track];d['duration']=cursor
meta.update(draft_id=d['id'],draft_name=NAME,draft_fold_path=str(DEST),draft_root_path=str(ROOT),draft_cover='',tm_duration=cursor,tm_draft_create=now,tm_draft_modified=now,tm_draft_removed=0,draft_materials_copied_info=[])
meta['draft_materials']=copy.deepcopy(observed_meta['draft_materials'])
for group in meta['draft_materials']:group['value']=imports if group['type']==0 else []
# Verify references, contiguous coverage, media-bin parity, range limits and no excluded media.
ids={m['id'] for vs in d['materials'].values() if isinstance(vs,list) for m in vs if isinstance(m,dict) and 'id' in m};t=0
for s in track['segments']:
 assert s['material_id'] in ids and all(x in ids for x in s['extra_material_refs'])
 assert s['target_timerange']['start']==t;t+=s['target_timerange']['duration']
assert t==d['duration'] and t<=180000000
assert {m['path'] for m in d['materials']['videos']}=={m['file_Path'] for m in imports}
save(STAGE/'draft_info.json',d);save(STAGE/'draft_meta_info.json',meta)
entry=copy.deepcopy(next(x for x in root['all_draft_store'] if x['draft_name']=='1202'));entry.update({k:meta[k] for k in entry if k in meta});entry.update(draft_json_file=str(DEST/'draft_info.json'),draft_timeline_materials_size=sum(Path(v['material']['path']).stat().st_size for v in cache.values()))
save(O/'desktop_episode/root_entry.json',entry)
save(O/'edit_manifest.json',{'episode_id':'S2E13','status':'file_validated_desktop_open_pending','scope':'full approved story, pre-voiceover rough cut','capcut_version':'9.9.0','project_name':NAME,'staged_path':str(STAGE),'native_path':str(DEST),'duration_seconds':cursor/1e6,'canvas':d['canvas_config'],'fps':60,'media_count':len(cache),'segment_count':len(manifest),'segments':manifest,'beats':beats,'narration_recorded':False,'captions_finalized':False,'audio_direct_listening':False,'validation':{'source_checksums':True,'source_ranges':True,'material_references':True,'media_bin_parity':True,'contiguous_timeline':True,'excluded_assets_absent':True}})
def stamp(sec):return f'{int(sec)//60:02}:{sec%60:05.2f}'
guide=['# S2E13 voiceover recording guide','',f'Project: {NAME}. Runtime: {stamp(cursor/1e6)}. Timings are provisional; adjust them to your natural delivery.','', 'Pictures are laid out first. Muted sections are ready for your narration. Original-audio sections are marked below. No synthetic voice or final captions were added.','']
for b in beats:
 guide += [f"## {b['beat_id']} — {b['title']} ({stamp(b['timeline_start_seconds'])}–{stamp(b['timeline_end_seconds'])})",'',b['voiceover'],'']
 for x in manifest:
  if x['beat_id']==b['beat_id'] and x['volume']:
   guide += [f"Leave {stamp(x['timeline_start_seconds'])}–{stamp(x['timeline_end_seconds'])} for original sound from {x['asset_id']} ({x['source_start_seconds']:.2f}–{x['source_end_seconds']:.2f}s in source). Audition the cut before recording around it.",'']
guide += ['After recording, use actual speech for auto captions and check their position. Thumbnail: season/episode/title in bold Bebas Neue. Export preference: 2K, 60 FPS, bitrate setting 75; AI Ultra HD, optical flow and Smart HDR off. Export controls have not been applied or verified.']
(O/'voiceover_guide.md').write_text('\n'.join(guide)+'\n')
review=['# S2E13 rough-cut review','',f'Full episode staged: {stamp(cursor/1e6)}, {len(manifest)} editable segments, {len(cache)} source materials, 9:16 at 1440×2560, 60 FPS.','', 'Passed file checks: original checksums, existing media paths, source-range limits, material IDs, contiguous timeline, media-bin entries and preparation-footage exclusions. Native playback and framing remain creator review tasks.','', '## Targeted checks','', '- First opening: confirm whether corrected media-bin entries eliminate the relink prompt. If not, report the exact dialog; do not assume labels are wrong.', '- B03 lounge: original audio is muted. Laundry and showers are creator-confirmed narration; no matching shower footage is claimed.', '- B04 original chair explanation: source A001 20.55–24.35s. Confirm its complete phrasing and cut boundaries.', '- B05: the A011/A001 shots show the fishing setup, but exact rod-holder correspondence needs your review.', '- B06: A002 1.90–2.95s should retain only “let’s go”; verify no preceding “baby” or following speech leaks in. All other A002 portions are muted; the disputed cast count and fish-health remark are not used.', '- B08 and B10: A014 center-fill framing may make the dog/boat hard to see. Review framing; B10 is a thematic reprise, not another trip.', '- B09: A022 12–14.1s is muted lead-in, then 14.1–19s keeps the reaction. Verify speech and crop across the family; wider source content may fall outside the portrait frame.', '- Timing uses the approved script estimate; some stills are intentionally held for narration. Adjust picture after recording.', '- HEIC photographs are represented by labeled JPEG derivatives, with originals preserved.','', '## Deliberately unfinished','', 'No final captions, music, voiceover, thumbnail cover or export. No app was opened or controlled by the Editor. Do not move source footage or editor/media derivatives while editing this project.']
(O/'editor_review.md').write_text('\n'.join(review)+'\n')
print(json.dumps({'project':NAME,'duration_seconds':cursor/1e6,'editable_segments':len(manifest),'materials':len(cache),'checks':'passed'}))
