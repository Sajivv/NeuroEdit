#!/usr/bin/env python3
"""Deterministic local processing for the supervised Footage Intelligence skill."""
import argparse, csv, hashlib, json, math, re, stat, sys, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
CAPSTONE = SKILL.parents[1]
EXTENSIONS = {'.mov', '.mp4', '.m4v', '.heic', '.jpg', '.jpeg', '.png'}

def read(p):
    return json.loads(p.read_text())

def save(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    temp = p.with_suffix(p.suffix + '.tmp')
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    temp.replace(p)

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def inside(root, value):
    p = (root / value).resolve()
    if not p.is_relative_to(root):
        raise ValueError(f'Path escapes episode: {value}')
    return p

def assets(root):
    reviewed = root / 'footage_inventory.json'
    scanned = root / 'analysis/skill/scan.json'
    return read(reviewed)['assets'] if reviewed.exists() else read(scanned)['assets'] if scanned.exists() else []

def extract(root, archive):
    archive = archive.resolve()
    if not archive.is_relative_to(root):
        raise ValueError('Place the ZIP inside the episode folder first.')
    dest = root / 'footage'
    with zipfile.ZipFile(archive) as z:
        seen = set()
        for entry in z.infolist():
            p = inside(dest.resolve(), entry.filename)
            if stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError('ZIP contains a symbolic link')
            if p in seen or p.exists():
                raise ValueError(f'Extraction collision: {entry.filename}')
            seen.add(p)
        z.extractall(dest)
    print(f'Extracted {len(seen)} entries; archive preserved.')

def scan(root):
    import av
    import pillow_heif
    from PIL import Image, ImageDraw, ImageOps
    pillow_heif.register_heif_opener()
    out = root / 'analysis/skill'
    out.mkdir(parents=True, exist_ok=True)
    existing = assets(root)
    bypath = {a['source_path']: a for a in existing}
    next_id = max([int(a['asset_id'].rsplit('A', 1)[1]) for a in existing] or [0]) + 1
    results = []
    for p in sorted((root / 'footage').rglob('*')):
        if not p.is_file() or p.suffix.lower() not in EXTENSIONS:
            continue
        rel = str(p.relative_to(root))
        prior = bypath.get(rel)
        if prior:
            aid = prior['asset_id']
        else:
            aid = f'{root.name}-A{next_id:03d}'
            next_id += 1
        r = {'asset_id': aid, 'filename': p.name, 'source_path': rel,
             'original_filename': prior.get('original_filename', p.name) if prior else p.name,
             'sha256': digest(p), 'type': 'video' if p.suffix.lower() in {'.mov', '.mp4', '.m4v'} else 'photo',
             'visual_review': 'not_reviewed', 'audio_review': 'not_reviewed'}
        try:
            frames = []
            if r['type'] == 'video':
                with av.open(str(p)) as container:
                    stream = container.streams.video[0]
                    duration = float(stream.duration * stream.time_base) if stream.duration else float(container.duration or 0) / av.time_base
                    r.update(duration_seconds=duration, width=stream.width, height=stream.height,
                             fps=float(stream.average_rate or 0), has_audio=bool(container.streams.audio),
                             embedded_metadata=dict(container.metadata))
                    r['sampled_seconds'] = []
                    times = sorted(set([0., max(0, duration * .95)] + [float(x) for x in range(3, math.ceil(duration), 3)]))
                    import subprocess, io, imageio_ffmpeg
                    for second in times:
                        result = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error',
                            '-ss', str(second), '-i', str(p), '-frames:v', '1',
                            '-vf', 'scale=280:180:force_original_aspect_ratio=decrease',
                            '-f', 'image2pipe', '-vcodec', 'mjpeg', '-'], capture_output=True, check=True)
                        if result.stdout:
                            img = Image.open(io.BytesIO(result.stdout)).convert('RGB')
                            frames.append((second, img.copy()))
                            r['sampled_seconds'].append(second)
                    r['sample_time_note'] = 'Requested seek times; exact decoded frame time may differ by a frame.'
            else:
                img = ImageOps.exif_transpose(Image.open(p))
                r.update(width=img.width, height=img.height)
                exif = img.getexif()
                try:
                    r['photo_gps_raw'] = {str(k): str(v) for k, v in exif.get_ifd(34853).items()}
                    r['photo_gps_status'] = 'raw_tags_available' if r['photo_gps_raw'] else 'no_exif_gps_found'
                except Exception as e:
                    r['photo_gps_status'] = f'not_decoded: {e}'
                img.thumbnail((280, 180))
                frames = [(0, img.convert('RGB'))]
            r['preview_sheets'] = []
            for base in range(0, len(frames), 20):
                batch = frames[base:base + 20]
                sheet = Image.new('RGB', (1200, math.ceil(len(batch) / 4) * 215), 'white')
                draw = ImageDraw.Draw(sheet)
                for i, (second, img) in enumerate(batch):
                    x, y = i % 4 * 300, i // 4 * 215
                    draw.text((x + 4, y + 3), f'{aid} @ {second:.2f}s', fill='black')
                    sheet.paste(img, (x + (300 - img.width) // 2, y + 25))
                path = out / f'{aid}_samples_{base // 20 + 1:02d}.jpg'
                sheet.save(path, quality=85)
                r['preview_sheets'].append(str(path.relative_to(root)))
        except Exception as e:
            r['processing_error'] = str(e)
        results.append(r)
        print(aid, 'ERROR' if 'processing_error' in r else 'processed', flush=True)
    save(out / 'scan.json', {'episode_id': root.name, 'status': 'raw_processing_not_agent_review', 'assets': results})
    print(f'Scanned {len(results)} files; reviewed inventory unchanged.')
    if any('processing_error' in r for r in results):
        raise SystemExit(1)

def audio(root):
    import av
    import numpy as np
    from faster_whisper import WhisperModel
    model = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=6,
                         download_root=str(SKILL / 'models'))
    method = 'small.en-int8-vad-words-v1'
    for a in assets(root):
        if a['type'] != 'video' or a.get('has_audio') is False:
            continue
        p = inside(root, a['source_path'])
        sha = digest(p)
        dest = root / 'analysis/skill/audio' / (a['asset_id'] + '.json')
        if dest.exists() and read(dest).get('source_sha256') == sha and read(dest).get('method') == method:
            print(a['asset_id'], 'cached', flush=True)
            continue
        try:
            with av.open(str(p)) as container:
                resampler = av.AudioResampler(format='s16', layout='mono', rate=16000)
                pieces = [x.to_ndarray().flatten() for f in container.decode(audio=0) for x in resampler.resample(f)]
                pieces.extend(x.to_ndarray().flatten() for x in resampler.resample(None))
            samples = np.concatenate(pieces).astype(np.float32) / 32768 if pieces else np.zeros(0, dtype=np.float32)
            segments, _ = model.transcribe(samples, language='en', beam_size=5, vad_filter=True,
                                           word_timestamps=True, condition_on_previous_text=False)
            speech = [{'start_seconds': s.start, 'end_seconds': s.end, 'text': s.text.strip(),
                       'avg_logprob': s.avg_logprob, 'words': [{'start_seconds': w.start, 'end_seconds': w.end,
                       'word': w.word, 'probability': w.probability} for w in s.words or []]} for s in segments]
            rms = float(np.sqrt(np.mean(samples ** 2))) if len(samples) else 0
            peak = float(np.max(np.abs(samples))) if len(samples) else 0
            save(dest, {'asset_id': a['asset_id'], 'source_sha256': sha, 'method': method,
                        'duration_seconds': len(samples) / 16000, 'transcript_segments': speech,
                        'rms_dbfs': 20 * math.log10(rms) if rms else None,
                        'peak_dbfs': 20 * math.log10(peak) if peak else None,
                        'direct_listening': False, 'non_speech_classification': False,
                        'caption_accuracy': 'unverified'})
            print(a['asset_id'], 'transcribed', flush=True)
        except Exception as e:
            print(a['asset_id'], 'ERROR', str(e), flush=True)
            raise

def label(root, aid, description):
    inventory = root / 'footage_inventory.json'
    data = read(inventory)
    asset = next(a for a in data['assets'] if a['asset_id'] == aid)
    old = inside(root, asset['source_path'])
    clean = re.sub(r'[^\w .-]+', '', description).strip(' .')[:100]
    if not clean:
        raise ValueError('Description is empty')
    new = old.with_name(f'{aid} - {clean}{old.suffix}')
    if new == old:
        print('Already labeled'); return
    if new.exists():
        raise ValueError('Destination exists')
    oldname, oldrel = old.name, str(old.relative_to(root))
    newrel = str(new.relative_to(root))
    # Read and prepare known text references before touching media. Raw previews remain historical evidence.
    prepared = []
    paths = list(root.glob('*.json')) + list(root.glob('*.csv')) + list(root.glob('*.md'))
    paths += list((root / 'analysis').glob('*.json')) + list((root / 'analysis/audio').glob('*.json'))
    for path in paths:
        if path.suffix == '.json':
            value = read(path)
            def update(x):
                if isinstance(x, dict):
                    if x.get('asset_id') == aid:
                        x.setdefault('original_filename', asset.get('original_filename', oldname))
                        x.setdefault('original_source_path', asset.get('original_source_path', oldrel))
                        for key in ['filename', 'source_filename']:
                            if key in x: x[key] = new.name
                        if 'source_path' in x: x['source_path'] = newrel
                        if 'label' in x: x['label'] = clean
                    for v in list(x.values()): update(v)
                elif isinstance(x, list):
                    for v in x: update(v)
            update(value)
            prepared.append((path, json.dumps(value, indent=2, ensure_ascii=False) + '\n'))
        else:
            # Original-name columns are provenance and must never be rewritten.
            if path.suffix == '.csv':
                import io
                reader = csv.DictReader(io.StringIO(path.read_text())); keys = reader.fieldnames; rows = list(reader)
                for row in rows:
                    if row.get('asset_id') == aid:
                        for key in ['filename', 'source_filename']:
                            if key in row: row[key] = new.name
                        if 'source_path' in row: row['source_path'] = newrel
                        if 'label' in row: row['label'] = clean
                buf = io.StringIO(); writer = csv.DictWriter(buf, fieldnames=keys); writer.writeheader(); writer.writerows(rows)
                text = buf.getvalue()
            else:
                text = path.read_text().replace(oldrel, newrel).replace(oldname, new.name)
            prepared.append((path, text))
    save(root / 'analysis/skill/rename_pending.json', {'asset_id': aid, 'old': oldrel, 'new': newrel})
    old.rename(new)
    for path, text in prepared:
        path.write_text(text)
    if digest(new) != asset['sha256']:
        raise ValueError('Checksum mismatch after rename')
    (root / 'analysis/skill/rename_pending.json').unlink()
    print('Labeled', new.name)

def check(root):
    d = read(root / 'footage_inventory.json'); seen = set(); errors = []
    for a in d['assets']:
        aid = a['asset_id']
        if aid in seen: errors.append(f'Duplicate ID: {aid}')
        seen.add(aid)
        p = inside(root, a['source_path'])
        if not p.exists(): errors.append(f'Missing: {aid}'); continue
        if p.name != a['filename']: errors.append(f'Filename mismatch: {aid}')
        if digest(p) != a['sha256']: errors.append(f'Checksum mismatch: {aid}')
        for segment in a.get('candidate_segments', []):
            start, end = segment.get('start_seconds'), segment.get('end_seconds')
            if start is None or start < 0 or start >= a.get('duration_seconds', 0): errors.append(f'Invalid segment start: {aid}')
            if end is not None and not start < end <= a.get('duration_seconds', 0): errors.append(f'Invalid segment end: {aid}')
    q = root / 'review_questions.json'
    if q.exists():
        for item in read(q)['questions']:
            if item['asset_id'] not in seen or not inside(root, item['source_path']).exists(): errors.append(f'Broken question: {item["question_id"]}')
    if (root / 'analysis/skill/rename_pending.json').exists(): errors.append('Unfinished rename: reconcile journal before continuing')
    print(json.dumps({'asset_count': len(seen), 'errors': errors}, indent=2))
    if errors: raise SystemExit(1)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['extract', 'scan', 'audio', 'label', 'check'])
    parser.add_argument('episode', type=Path)
    parser.add_argument('--zip', type=Path)
    parser.add_argument('--id')
    parser.add_argument('--description')
    args = parser.parse_args(); root = args.episode.resolve()
    if not root.is_relative_to(CAPSTONE) or not re.fullmatch(r'S\d+E\d+', root.name):
        parser.error('Episode must be an S<number>E<number> folder under Capstone')
    if args.command == 'extract':
        if not args.zip: parser.error('--zip required')
        root.mkdir(parents=True, exist_ok=True); extract(root, args.zip)
    elif args.command == 'label':
        if not args.id or not args.description: parser.error('--id and --description required')
        label(root, args.id, args.description)
    else:
        {'scan': scan, 'audio': audio, 'check': check}[args.command](root)

if __name__ == '__main__':
    main()
