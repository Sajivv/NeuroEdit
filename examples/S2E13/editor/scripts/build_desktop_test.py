"""Stage a disposable native CapCut compatibility timeline from observed 9.9 schemas."""
import copy, hashlib, json, time, uuid
from pathlib import Path
import os
E=Path(__file__).resolve().parents[2]
O=E/'editor'; ROOT=Path(os.environ.get('CAPCUT_DRAFTS_DIR', str(Path.home() / 'Movies/CapCut/User Data/Projects/com.lveditor.draft')))
NAME='NeuroEdit S2E13 - Compatibility Test'
DEST=ROOT/NAME
STAGE=O/'desktop_test'/NAME
if STAGE.exists(): raise SystemExit('Staged project already exists; do not regenerate IDs silently.')
STAGE.mkdir(parents=True)
def uid():return str(uuid.uuid4()).upper()
def load(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2))
blank=load(ROOT/'1202/draft_info.json'); example=load(ROOT/'1202 (1)/draft_info.json')
meta=load(ROOT/'1202/draft_meta_info.json');root=load(ROOT/'root_meta_info.json')
backup=O/'backups/format_reference';backup.mkdir(parents=True,exist_ok=True)
for p in [ROOT/'1202/draft_info.json',ROOT/'1202/draft_meta_info.json',ROOT/'1202 (1)/draft_info.json',ROOT/'root_meta_info.json']:
 (backup/(p.parent.name+'-'+p.name)).write_bytes(p.read_bytes())
assets={a['asset_id']:a for a in load(E/'footage_inventory.json')['assets']}
# These are test selections, not approved final episode boundaries.
shots=[(5,0,4,0),(8,0,3,0),(2,0,1.98,0),(2,1.98,.84,1),(19,0,4,0)]
material_template=example['materials']['videos'][0]
segment_template=example['tracks'][0]['segments'][0]
extra_templates={m['id']:(k,m) for k,vs in example['materials'].items() if isinstance(vs,list) for m in vs if isinstance(m,dict) and 'id' in m}
d=copy.deepcopy(blank);d['id']=uid();d['name']=NAME;d['path']=str(DEST);d['canvas_config']={'background':None,'height':2560,'width':1440,'ratio':'9:16'};d['fps']=60
track=copy.deepcopy(example['tracks'][0]);track.update(id=uid(),name='S2E13 picture and original audio',is_default_name=False,segments=[])
d['materials']={k:[] if isinstance(v,list) else copy.deepcopy(v) for k,v in blank['materials'].items()}
manifest=[];cursor=0
from PIL import Image,ImageOps
import pillow_heif
pillow_heif.register_heif_opener()
for num,start,duration,volume in shots:
 a=assets[f'S2E13-A{num:03}'];src=E/a['source_path'];is_photo=a['type']!='video'
 assert src.is_file()
 if not is_photo: assert start+duration<=a['duration_seconds']+.01
 w,h=a['width'],a['height']
 if is_photo:
  converted=O/'media'/f"{a['asset_id']} - portrait.jpg";converted.parent.mkdir(exist_ok=True)
  im=ImageOps.exif_transpose(Image.open(src)).convert('RGB');w,h=im.size;im.save(converted,quality=96);src=converted
 elif num==8:w,h=h,w # source carries a -90 degree display matrix; CapCut decodes its orientation.
 m=copy.deepcopy(material_template);m.update(id=uid(),path=str(src),material_name=src.name,width=w,height=h,duration=10800000000 if is_photo else round(a['duration_seconds']*1e6),type='photo' if is_photo else 'video',has_audio=not is_photo,material_id='',local_material_id='',local_id='')
 d['materials']['videos'].append(m)
 s=copy.deepcopy(segment_template);s.update(id=uid(),material_id=m['id'],extra_material_refs=[],source_timerange={'start':round(start*1e6),'duration':round(duration*1e6)},target_timerange={'start':cursor,'duration':round(duration*1e6)},volume=volume,last_nonzero_volume=1.0,desc=a['asset_id'])
 for old in segment_template['extra_material_refs']:
  k,t=extra_templates[old];t=copy.deepcopy(t);t['id']=uid();d['materials'].setdefault(k,[]).append(t);s['extra_material_refs'].append(t['id'])
 # CapCut fits by default; enlarge the fitted picture uniformly to cover 9:16.
 scale=max((w/h)/(9/16),(9/16)/(w/h));s['clip']['scale']={'x':scale,'y':scale};s['clip']['rotation']=0;s['clip']['transform']={'x':0.0,'y':0.0}
 track['segments'].append(s)
 manifest.append({'asset_id':a['asset_id'],'source_path':str(src),'original_path':a['source_path'],'source_start_seconds':start,'duration_seconds':duration,'timeline_start_seconds':cursor/1e6,'volume':volume,'segment_id':s['id'],'material_id':m['id'],'framing':'center fill; creator must confirm subjects and orientation','beat_id':'B01','decision_ids':['D01'],'test_only':True})
 cursor+=round(duration*1e6)
d['tracks']=[track];d['duration']=cursor
now=time.time_ns()//1000
meta.update(draft_id=d['id'],draft_name=NAME,draft_fold_path=str(DEST),draft_root_path=str(ROOT),draft_cover='',tm_duration=cursor,tm_draft_create=now,tm_draft_modified=now,tm_draft_removed=0,draft_materials=[],draft_materials_copied_info=[])
# Populate the imported-media bin using the observed desktop metadata schema.
# Timeline paths alone were not sufficient to establish a clean initial import.
observed_meta=load(ROOT/'1202 (1)/draft_meta_info.json')
bin_template=next(x for g in observed_meta['draft_materials'] for x in g['value'] if x.get('metetype')=='video')
imports=[];seen=set()
for x in manifest:
 path=x['source_path']
 if path in seen:continue
 seen.add(path);asset=assets[x['asset_id']];item=copy.deepcopy(bin_template)
 item.update(id=uid(),file_Path=path,extra_info=Path(path).name,metetype='photo' if asset['type']!='video' else 'video',duration=0 if asset['type']!='video' else round(asset['duration_seconds']*1e6),width=asset['width'],height=asset['height'],create_time=now//1000000,import_time=now//1000000,import_time_ms=now)
 item['roughcut_time_range']={'start':0,'duration':item['duration']};imports.append(item)
meta['draft_materials']=copy.deepcopy(observed_meta['draft_materials'])
for group in meta['draft_materials']:group['value']=imports if group['type']==0 else []
# Validate all references and exactly contiguous editable segments.
ids={m['id'] for vs in d['materials'].values() if isinstance(vs,list) for m in vs if isinstance(m,dict) and 'id' in m}
t=0
for s in track['segments']:
 assert s['material_id'] in ids and all(x in ids for x in s['extra_material_refs'])
 assert s['target_timerange']['start']==t;t+=s['target_timerange']['duration']
assert t==d['duration']
save(STAGE/'draft_info.json',d);save(STAGE/'draft_meta_info.json',meta)
entry=copy.deepcopy(root['all_draft_store'][1]);entry.update({k:meta[k] for k in entry if k in meta});entry.update(draft_json_file=str(DEST/'draft_info.json'),draft_timeline_materials_size=sum(Path(x['source_path']).stat().st_size for x in manifest))
save(O/'desktop_test/root_entry.json',entry)
save(O/'edit_manifest.json',{'episode_id':'S2E13','status':'file_validated_desktop_open_pending','scope':'13.66-second compatibility test; full episode deferred until desktop acceptance','capcut_version':'9.9.0','project_name':NAME,'staged_path':str(STAGE),'native_path':str(DEST),'duration_seconds':cursor/1e6,'canvas':d['canvas_config'],'fps':60,'segments':manifest,'narration_recorded':False,'captions_finalized':False,'audio_direct_listening':False})
(O/'voiceover_guide.md').write_text('# S2E13 test recording guide\n\nThis short project tests native CapCut compatibility before the full episode. It is not the full script edit.\n\nOpening reference: “Here’s what my first visit to Hope Springs Marina in Stafford was like—and what I caught from a fishing pontoon.”\n\nThe 13.66-second test intentionally includes three source videos, a still and a split original-audio reaction. No narration has been generated. Record nothing until the desktop compatibility test is accepted. The full beat-by-beat guide will accompany the episode rough cut.\n')
(O/'editor_review.md').write_text('# Desktop compatibility review\n\nFile-level checks passed: sources exist, source ranges are within inventory durations, all material references resolve, segments are contiguous, 9:16 canvas and 60 FPS are saved.\n\nDesktop opening and playback are not yet checked. Open “'+NAME+'” and confirm:\n\n- All five segments load and remain separately editable.\n- The pontoon clip (4–7 seconds, A008) is upright; its source has rotation metadata.\n- Center-fill framing keeps important content visible, especially the final portrait still.\n- A002 is muted except the provisional “let’s go” excerpt at 8.98–9.82 seconds. Check its boundaries; audio has not been directly auditioned.\n- The last still loads from the JPEG derivative; original HEIC is preserved.\n\nNo music, synthetic voice, final captions or export is included. 2K is represented here as a 1440×2560 working canvas; bitrate 75 and enhancement settings remain export preferences for later review. Full-episode assembly awaits test acceptance.\n')
print(json.dumps({'staged':str(STAGE),'duration':cursor/1e6,'segments':len(manifest),'checks':'passed'}))
