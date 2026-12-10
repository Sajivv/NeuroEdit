"""Register the staged rough cut as a NEW project; do not modify existing projects."""
import hashlib,json,shutil,subprocess,time
from pathlib import Path
O=Path(__file__).resolve().parents[1]
entry=json.loads((O/'desktop_episode/root_entry.json').read_text())
dest=Path(entry['draft_fold_path']);root=dest.parent/'root_meta_info.json'
processes=subprocess.check_output(['/bin/ps','-axo','comm='],text=True)
if any(line.strip().endswith('/CapCut.app/Contents/MacOS/CapCut') for line in processes.splitlines()):
 raise SystemExit('CapCut is running. Save and close CapCut before installing this project.')
if dest.exists():raise SystemExit('Target exists; refusing to overwrite it.')
before=root.read_bytes();r=json.loads(before)
if any(e.get('draft_id')==entry['draft_id'] or e.get('draft_fold_path')==str(dest) for e in r['all_draft_store']):raise SystemExit('Project already registered; refusing duplicate.')
backup=O/'backups'/('native-registration-'+str(time.time_ns()));backup.mkdir(parents=True)
(backup/'root_meta_info.json').write_bytes(before)
source=O/'desktop_episode'/dest.name
assert (source/'draft_info.json').is_file()
if root.read_bytes()!=before:raise SystemExit('Draft list changed; retry from latest baseline.')
shutil.copytree(source,dest)
r['all_draft_store'].insert(0,entry);r['draft_ids']=len(r['all_draft_store'])
if root.read_bytes()!=before:raise SystemExit('Draft list changed; new folder preserved but registration not written.')
tmp=root.with_name('root_meta_info.neuroedit.tmp');tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2));tmp.replace(root)
after=json.loads(root.read_text());assert any(e.get('draft_id')==entry['draft_id'] for e in after['all_draft_store'])
for p in ['draft_info.json','draft_meta_info.json']:assert (dest/p).read_bytes()==(source/p).read_bytes()
m=json.loads((O/'edit_manifest.json').read_text());m['native_registration']='verified';m['registration_backup']=str(backup);(O/'edit_manifest.json').write_text(json.dumps(m,indent=2))
print('Registered new project: '+dest.name+'; existing projects unchanged. Desktop opening remains pending.')
