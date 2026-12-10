"""Stage evaluator-approved picture changes and editable timed captions in native CapCut."""
import json,copy,uuid,hashlib,shutil,time,textwrap,re
from pathlib import Path
O=Path(__file__).resolve().parents[1];E=O.parent;R=O/'revisions/r005';load=lambda p:json.loads(p.read_text());uid=lambda:str(uuid.uuid4()).upper()
m=load(O/'edit_manifest.json');native=Path(m['native_path'])
if (R/'installed.json').exists():raise SystemExit('Revision already installed')
if not (R/'baseline').exists():shutil.copytree(native,R/'baseline')
for n in ['edit_manifest.json','voiceover_guide.md','editor_review.md']:shutil.copy2(O/n,R/('previous_'+n))
d=load(native/'draft_info.json');original=copy.deepcopy(d);vt=next(t for t in d['tracks'] if t['type']=='video');assert not d['materials']['texts'],'Existing text needs reconciliation'
byid={s['id']:s for s in vt['segments']};rows={x['segment_id']:x for x in m['segments']}
# B05: split existing video coverage to place the 1.5s live-well image over the feature words.
b5=[x for x in m['segments'] if x['beat_id']=='B05'];assert len(b5)==3
first,other,photo=[copy.deepcopy(byid[x['segment_id']]) for x in b5]
start=first['target_timerange']['start'];end=photo['target_timerange']['start']+photo['target_timerange']['duration']
first['target_timerange']={'start':start,'duration':35300000-start};first['source_timerange']['duration']=35300000-start
photo['target_timerange']={'start':35300000,'duration':1500000}
other['target_timerange']={'start':36800000,'duration':2500000}
tail=copy.deepcopy(byid[b5[0]['segment_id']]);tail['id']=uid();tail['target_timerange']={'start':39300000,'duration':end-39300000};tail['source_timerange']={'start':first['source_timerange']['start']+first['source_timerange']['duration'],'duration':end-39300000}
i=next(i for i,s in enumerate(vt['segments']) if s['id']==b5[0]['segment_id']);vt['segments'][i:i+3]=[first,photo,other,tail]
rows[tail['id']]=copy.deepcopy(b5[0]);rows[tail['id']]['segment_id']=tail['id']
# B07: exchange the existing still placements, leaving the intermediate video intact.
b7=[x for x in m['segments'] if x['beat_id']=='B07'];s0=byid[b7[0]['segment_id']];s2=byid[b7[2]['segment_id']];s0['target_timerange']['start'],s2['target_timerange']['start']=s2['target_timerange']['start'],s0['target_timerange']['start']
vt['segments'].sort(key=lambda s:s['target_timerange']['start'])
# Caption words from actual narration; no captions for quiet secondary dialogue beneath it.
trans=load(O/'revisions/r004/voiceover_transcript.json');checks=load(R/'caption_audio_checks.json');words=[w for s in trans['segments'] for w in s['words']];cues=[];uncertain=[]
def cue_group(ws,kind,source_label):
 if not ws:return
 groups=[];cur=[]
 for w in ws:
  if cur and w['word'].strip().lower() in ['hope','live']:
   groups.append(cur);cur=[]
  proposed=cur+[w];txt=' '.join(x['word'].strip() for x in proposed)
  if cur and (len(proposed)>7 or len(txt)>46 or len(textwrap.wrap(txt,width=25,break_long_words=False,break_on_hyphens=False))>2 or proposed[-1]['end']-proposed[0]['start']>2.6 or w['start']-cur[-1]['end']>.55):groups.append(cur);cur=[]
  cur.append(w)
  if w['word'].strip().endswith(('.','!','?')) and len(cur)>=3:groups.append(cur);cur=[]
 if cur:groups.append(cur)
 for j,g in enumerate(groups):
  txt=' '.join(x['word'].strip() for x in g);lines=textwrap.wrap(txt,width=25,break_long_words=False,break_on_hyphens=False)
  assert len(lines)<=2,(txt,lines)
  start=max(0,round((g[0]['start']-.03)*1e6));limit=round((groups[j+1][0]['start']-.03)*1e6) if j+1<len(groups) else round((g[-1]['end']+.14)*1e6)
  end=min(round((g[-1]['end']+.14)*1e6),limit,d['duration']);end=max(end,start+100000)
  cues.append({'id':uid(),'start_us':start,'end_us':end,'text':'\n'.join(lines),'plain_text':txt,'kind':kind,'source':source_label,'word_confidence_min':min(float(x.get('probability',1)) for x in g)})
for idx,a in enumerate(next(t for t in d['tracks'] if t['type']=='audio')['segments']):
 src=a['source_timerange']['start']/1e6;end=src+a['source_timerange']['duration']/1e6;t=a['target_timerange']['start']/1e6
 ws=[{**w,'start':t+w['start']-src,'end':t+w['end']-src} for w in words if w['start']>=src and w['end']<=end]
 # Raw recognition is preserved, including the two-pass-agreed "it didn't"; flag rather than rewrite to old script.
 cue_group(ws,'narration',m['narration_clips'][idx]['beat_id'])
for label,aid in [('chair','S2E13-A001'),('reaction','S2E13-A002')]:
 check=next(x for x in checks if x['label']==label);segments=[s for s in vt['segments'] if s['volume']==1 and rows[s['id']]['asset_id']==aid]
 assert len(segments)==1;s=segments[0];src=s['source_timerange']['start']/1e6;target=s['target_timerange']['start']/1e6
 ws=[w for z in check['segments'] for w in z['words']]
 if label=='chair':ws=[w for w in ws if w['word'].strip().lower()!='and' or w['start']>20.7] # unsupported leading "and" absent from full-clip transcript
 ws=[{**w,'start':target+w['start']-src,'end':target+w['end']-src} for w in ws]
 cue_group(ws,'original_audio',aid)
# Family wording agreed across passes/context; do not guess the disputed shouted name.
family=[s for s in vt['segments'] if rows[s['id']]['asset_id']=='S2E13-A022' and s['volume']==1]
def family_time(src):
 for s in family:
  a=s['source_timerange']['start']/1e6;b=a+s['source_timerange']['duration']/1e6
  if a<=src<=b:return s['target_timerange']['start']/1e6+src-a
 raise ValueError(src)
for a,b,text in [(15.68,17.14,'Eww!\nWhat are you doing?'),(18.4,18.9,'No!'),(19.9,22.28,'[unclear speech]')]:
 cues.append({'id':uid(),'start_us':round(family_time(a)*1e6),'end_us':round(family_time(b)*1e6),'text':text,'plain_text':text.replace('\n',' '),'kind':'original_audio','source':'S2E13-A022','word_confidence_min':None})
uncertain += [{'source':'S2E13-A022','source_range_seconds':[19.9,22.28],'reason':'ASR passes disagree on shouted names/words; caption deliberately marks unclear speech for creator correction.'},{'source':'B08','reason':'Both ASR passes read “it didn’t go far”; verify actual pronoun before final export.'},{'source':'S2E13-A001','reason':'Original chair wording is machine-transcribed; review fast caption reading and exact phrasing.'}]
cues.sort(key=lambda x:x['start_us'])
for i,c in enumerate(cues):
 if i and c['start_us']<cues[i-1]['end_us']:cues[i-1]['end_us']=c['start_us']
 assert 0<=c['start_us']<c['end_us']<=d['duration']
 c['characters_per_second']=round(len(c['plain_text'])/((c['end_us']-c['start_us'])/1e6),1)
# Native text material schema follows public pyCapCut's serializer. No rendered/burned caption assets.
text_segments=[]
def add_text(text,start,end,subtitle=True,y=-.56,size=7.5):
 mid=uid();sid=uid();style={'fill':{'alpha':1.0,'content':{'render_type':'solid','solid':{'alpha':1.0,'color':[1.0,1.0,1.0]}}},'range':[0,len(text)],'size':size,'bold':True,'italic':False,'underline':False,'strokes':[{'content':{'solid':{'alpha':1.0,'color':[0.0,0.0,0.0]}},'width':.065}]}
 mat={'id':mid,'content':json.dumps({'text':text,'styles':[style]},ensure_ascii=False),'typesetting':0,'alignment':1,'letter_spacing':0.0,'line_spacing':.02,'line_feed':1,'line_max_width':.82,'force_apply_line_max_width':False,'check_flag':15,'type':'subtitle' if subtitle else 'text','global_alpha':1.0};d['materials']['texts'].append(mat)
 s={'id':sid,'material_id':mid,'target_timerange':{'start':start,'duration':end-start},'source_timerange':None,'speed':1.0,'volume':1.0,'last_nonzero_volume':1.0,'common_keyframes':[],'keyframe_refs':[],'extra_material_refs':[],'enable_adjust':True,'enable_color_correct_adjust':False,'enable_color_curves':True,'enable_color_match_adjust':False,'enable_color_wheels':True,'enable_lut':True,'enable_smart_color_adjust':False,'reverse':False,'track_attribute':0,'track_render_index':2 if subtitle else 3,'render_index':2 if subtitle else 3,'visible':True,'clip':{'alpha':1.0,'flip':{'horizontal':False,'vertical':False},'rotation':0.0,'scale':{'x':1.0,'y':1.0},'transform':{'x':0.0,'y':y}},'uniform_scale':{'on':True,'value':1.0}}
 return s
for c in cues:
 c['position_y']=.48 if c['start_us']<3000000 else -.56
 text_segments.append(add_text(c['text'],c['start_us'],c['end_us'],y=c['position_y']))
track_template=d['tracks'][0]
captrack={'attribute':0,'flag':0,'id':uid(),'is_default_name':False,'name':'S2E13 captions — editable','segments':text_segments,'type':'text'};d['tracks'].append(captrack)
label_start=d['duration']-4000000;label=add_text('Hope Springs Marina\nStafford, VA',label_start,d['duration'],False,.64,7.2)
d['tracks'].append({'attribute':0,'flag':0,'id':uid(),'is_default_name':False,'name':'Closing marina label','segments':[label],'type':'text'})
# Metadata/range/reference checks. Caption presentation still needs actual app review.
assert next(t for t in d['tracks'] if t['type']=='audio')==next(t for t in original['tracks'] if t['type']=='audio')
orig_mats={v['id']:v for v in d['materials']['videos']};cursor=0;photos=0
for s in vt['segments']:
 assert s['target_timerange']['start']==cursor;cursor+=s['target_timerange']['duration'];mat=orig_mats[s['material_id']]
 if mat['type']=='photo':assert s['target_timerange']['duration']==1500000;photos+=1
 else:assert s['source_timerange']['start']+s['source_timerange']['duration']<=mat['duration']
assert cursor==d['duration'] and photos==8
prank_before=[s for t in original['tracks'] if t['type']=='video' for s in t['segments'] if rows[s['id']]['asset_id']=='S2E13-A022'];prank_after=[s for s in vt['segments'] if rows[s['id']]['asset_id']=='S2E13-A022'];assert prank_before==prank_after
patches=[]
for p in [native/'draft_info.json',*native.glob('Timelines/*/draft_info.json')]:
 raw=p.read_bytes();current=json.loads(raw);assert current['tracks']==original['tracks'],'Saved native copies differ; rebase needed'
 current['tracks']=copy.deepcopy(d['tracks']);current['materials']=copy.deepcopy(d['materials'])
 rel=p.relative_to(native);out=R/'files'/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(current,ensure_ascii=False,indent=2));patches.append({'relative_path':str(rel),'baseline_sha256':hashlib.sha256(raw).hexdigest()})
p=native/'draft_meta_info.json';raw=p.read_bytes();meta=json.loads(raw);meta['tm_draft_modified']=time.time_ns()//1000;(R/'files/draft_meta_info.json').write_text(json.dumps(meta,indent=2));patches.append({'relative_path':'draft_meta_info.json','baseline_sha256':hashlib.sha256(raw).hexdigest()})
new=[]
for s in vt['segments']:
 x=copy.deepcopy(rows[s['id']]);x.update(source_start_seconds=s['source_timerange']['start']/1e6,source_end_seconds=(s['source_timerange']['start']+s['source_timerange']['duration'])/1e6,duration_seconds=s['target_timerange']['duration']/1e6,timeline_start_seconds=s['target_timerange']['start']/1e6,timeline_end_seconds=(s['target_timerange']['start']+s['target_timerange']['duration'])/1e6);new.append(x)
m.update(revision=5,status='revision_5_staged',native_registration='revision_5_pending',segments=new,segment_count=len(new),duration_seconds=d['duration']/1e6,captions_added=True,captions_finalized=False,caption_count=len(cues),caption_review_flags=uncertain,closing_label_added=True)
(R/'edit_manifest.json').write_text(json.dumps(m,indent=2));(R/'patch_plan.json').write_text(json.dumps({'native_path':str(native),'duration_seconds':d['duration']/1e6,'patches':patches},indent=2));(R/'captions.json').write_text(json.dumps({'cues':cues,'review_flags':uncertain,'editable_text_material_source':'https://github.com/GuanYixuan/pyCapCut/blob/main/pycapcut/text_segment.py','actual_capcut_render_reviewed':False},indent=2))
def stamp(us):
 ms=round(us/1000);h,ms=divmod(ms,3600000);mi,ms=divmod(ms,60000);sec,ms=divmod(ms,1000);return f'{h:02}:{mi:02}:{sec:02},{ms:03}'
(R/'S2E13-captions.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(c['start_us'])} --> {stamp(c['end_us'])}\n{c['text']}" for i,c in enumerate(cues))+'\n')
shutil.copy2(O/'voiceover_guide.md',R/'voiceover_guide.md')
(R/'editor_review.md').write_text('''# Revision 5 — evaluator changes and captions

Implemented the two live-well photo alignment recommendations and closing marina label. All eight stills remain at 1.5 seconds; narration, full original-only moments, prank ending, gains and runtime are unchanged. B05 now uses a split of existing A011 coverage around the repositioned live-well photo; B07 exchanges its two still positions.

Added editable timed subtitle materials plus an SRT fallback from the actual recorded speech, with original chair and catch reactions and the family response. White bold sans-serif/default-system text with black outline, short two-line phrases, lower safe position; the closing location label is positioned separately above. Actual CapCut text rendering, font scaling, synchrony and occlusion still need creator review. This is the first native caption trial, not a claim of verified app rendering.

The disputed shouted family name is marked [unclear speech] instead of guessed. Confirm that ending, the exploration pronoun and the fast original chair phrase before export. Caption words remain machine-derived; corrected proper-name spelling is checked against creator context. No synthetic speech or narration rewrite.

Evaluator finding 002 was a listening check, not a demonstrated mix problem. Native listening is not available here, so the creator-approved 25%/100% mix is retained and the focused audition at 0:05–0:07 and 0:41–0:46 remains open. No claim of having heard those ranges is made.
''')
print(json.dumps({'duration':d['duration']/1e6,'picture_segments':len(new),'captions':len(cues),'photo_count':photos,'narration_unchanged':True,'prank_unchanged':True,'uncertain_caption_flags':len(uncertain)}))
