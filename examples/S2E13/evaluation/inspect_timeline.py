"""Read-only source sampling mapped onto the reviewed native timeline; not a CapCut render."""
from pathlib import Path
import json,av,math
from PIL import Image,ImageOps,ImageDraw
E=Path(__file__).resolve().parent;d=json.loads((E/'review_timeline.json').read_text());m=json.loads((E.parent/'editor/edit_manifest.json').read_text());byid={x['segment_id']:x for x in m['segments']};materials={v['id']:v for v in d['materials']['videos']};frames=[];rows=[]
for i,s in enumerate(d['tracks'][0]['segments']):
 mat=materials[s['material_id']];dur=s['target_timerange']['duration']/1e6;src=s['source_timerange']['start']/1e6;target=s['target_timerange']['start']/1e6;photo=mat['type']=='photo';offsets=[dur/2] if photo else [min(.12,dur/4),dur/2,max(dur-.12,dur*.75)]
 pics=[]
 for offset in offsets:
  actual=None
  if photo:im=ImageOps.exif_transpose(Image.open(mat['path'])).convert('RGB')
  else:
   with av.open(mat['path']) as c:
    st=c.streams.video[0];seek=src+offset;c.seek(int(seek/float(st.time_base)),stream=st)
    for f in c.decode(st):
     actual=float(f.pts*st.time_base)
     if actual>=seek:break
    im=f.to_image();im=im.rotate(f.rotation,expand=True) if f.rotation else im
  # Approximate static center-fill crop; not renderer output or complete motion inspection.
  pic=ImageOps.fit(im,(150,267));pics.append((pic,target+offset,actual))
  frames.append({'segment_id':s['id'],'asset_id':byid[s['id']]['asset_id'],'beat_id':byid[s['id']]['beat_id'],'timeline_seconds':target+offset,'requested_source_seconds':src+offset if not photo else None,'decoded_source_seconds':actual,'kind':'still' if photo else 'decoded_video_frame','native_transform':s.get('clip')})
 rows.append((byid[s['id']],pics,target,target+dur))
for page in range(math.ceil(len(rows)/4)):
 o=Image.new('RGB',(960,660),'#222222');dr=ImageDraw.Draw(o)
 for k,(x,pics,start,end) in enumerate(rows[page*4:page*4+4]):
  xx=(k%2)*480;yy=(k//2)*330;dr.text((xx+4,yy+4),f"{x['beat_id']} {x['asset_id']}  {start:.2f}-{end:.2f}s",fill='white')
  for j,(pic,t,actual) in enumerate(pics):o.paste(pic,(xx+j*157,yy+25));dr.text((xx+j*157,yy+298),f't={t:.2f}',fill='white')
 o.save(E/f'contact_{page+1:02}.jpg')
(E/'frame_coverage.json').write_text(json.dumps({'method':'accurate source seek followed by decode to requested PTS; static center-fill visualization, not CapCut output','samples':frames},indent=2))
# Project actual recorded-word times onto the audio track; original sound remains separately reviewed evidence.
trans=json.loads((E.parent/'editor/revisions/r004/voiceover_transcript.json').read_text());words=[w for s in trans['segments'] for w in s['words']];projected=[]
for i,s in enumerate(next(t for t in d['tracks'] if t['type']=='audio')['segments']):
 start=s['source_timerange']['start']/1e6;end=start+s['source_timerange']['duration']/1e6;target=s['target_timerange']['start']/1e6
 for w in words:
  if w['start']>=start and w['end']<=end:projected.append({**w,'timeline_start':target+w['start']-start,'timeline_end':target+w['end']-start,'beat_id':m['narration_clips'][i]['beat_id']})
(E/'projected_narration_words.json').write_text(json.dumps(projected,indent=2))
print({'picture_segments':len(rows),'sampled_frames_and_stills':len(frames),'contact_sheets':math.ceil(len(rows)/4)})
for w in projected:
 if w['word'].strip().lower() in ['rod','holders','live','well','dog','laundry','showers','nature','marina']:print(w['beat_id'],round(w['timeline_start'],2),round(w['timeline_end'],2),w['word'])
