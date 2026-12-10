"""Apply only validated revision files after checking CapCut is closed and baseline unchanged."""
import json,hashlib,shutil,subprocess,time
from pathlib import Path
O=Path(__file__).resolve().parents[1];R=O/'revisions/r005';plan=json.loads((R/'patch_plan.json').read_text());native=Path(plan['native_path'])
processes=subprocess.check_output(['/bin/ps','-axo','comm='],text=True)
if any(x.strip().endswith('/CapCut.app/Contents/MacOS/CapCut') for x in processes.splitlines()):raise SystemExit('CapCut is running. Save and quit it before installing the staged revision.')
for x in plan['patches']:
 p=native/x['relative_path']
 if hashlib.sha256(p.read_bytes()).hexdigest()!=x['baseline_sha256']:raise SystemExit('CapCut saved new changes since staging. Rebase before installing: '+x['relative_path'])
backup=O/'backups'/('revision-5-install-'+str(time.time_ns()));shutil.copytree(native,backup/'project')
root=native.parent/'root_meta_info.json';raw=root.read_bytes();(backup/'root_meta_info.json').write_bytes(raw);reg=json.loads(raw)
meta=json.loads((R/'files/draft_meta_info.json').read_text());matches=[e for e in reg['all_draft_store'] if e.get('draft_id')==meta['draft_id']];assert len(matches)==1
matches[0]['tm_duration']=meta['tm_duration'];matches[0]['tm_draft_modified']=meta['tm_draft_modified']
if root.read_bytes()!=raw:raise SystemExit('Project list changed; no writes applied.')
for x in plan['patches']:
 p=native/x['relative_path'];tmp=p.with_name(p.name+'.neuroedit.tmp');tmp.write_bytes((R/'files'/x['relative_path']).read_bytes());tmp.replace(p)
 assert p.read_bytes()==(R/'files'/x['relative_path']).read_bytes()
tmp=root.with_name('root_meta_info.neuroedit.tmp');tmp.write_text(json.dumps(reg,indent=2));tmp.replace(root)
m=json.loads((R/'edit_manifest.json').read_text());m.update(status='revision_5_installed_creator_review_pending',native_registration='revision_5_verified',registration_backup=str(backup));(O/'edit_manifest.json').write_text(json.dumps(m,indent=2))
for n in ['voiceover_guide.md','editor_review.md']:shutil.copy2(R/n,O/n)
print('Applied live-well alignment, closing label and editable captions. Native root and timeline copies verified; original project backed up.')

for name in ['captions.json','S2E13-captions.srt']:shutil.copy2(R/name,O/name)
(R/'installed.json').write_text(json.dumps({'native_path':str(native),'backup':str(backup),'installed':True},indent=2))
