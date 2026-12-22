import json, os, sys, subprocess, re, math
import urllib.request
import urllib.parse

# Usage: py gen_audio_tim_voicestudio.py <input_tim.json> <lang> <preset_voice> <out_audio.mp3> <out_tim.json> [gap_seconds]
# Uses local VoiceStudio API (supertonic3 presets). Generates per-step, concatenates, builds TIM.

API = "http://127.0.0.1:3900/generate"
ENGINE = "supertonic3"


def get_duration(path):
    r = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', path
    ], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except:
        return 0.0


def generate_step_wav(text, lang, preset_voice, out_wav):
    # multipart form-data
    boundary = '----VoicestudioBoundary7MA4YWxkTrZu0gW'
    def field(name, value):
        return (f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n').encode('utf-8')
    body = b''
    for name, value in [
        ('text', text),
        ('language', lang),
        ('preset_voice', preset_voice),
        ('engine', ENGINE),
        ('speed', '1.0'),
        ('num_step', '16'),
        ('denoise', 'true'),
    ]:
        body += field(name, value)
    body += f'--{boundary}--\r\n'.encode('utf-8')
    req = urllib.request.Request(API, data=body, headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}'
    })
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = resp.read()
    with open(out_wav, 'wb') as f:
        f.write(data)
    return get_duration(out_wav)


def split_words_to_structure(step_words, step_se, step_ph, step_t0_offset):
    # We don't get word boundaries from VoiceStudio; distribute proportionally.
    def words_from_text(t):
        return [w for w in re.split(r'\s+', t.strip()) if w]

    se_word_lists = [words_from_text(se[2]) for se in step_se]
    ph_word_lists = [words_from_text(ph[2]) for ph in step_ph]

    # fake tts words list = flattened original words with proportional timing
    orig_w_texts = []
    for ph in step_ph:
        for w in words_from_text(ph[2]):
            orig_w_texts.append(w)
    # no real timestamps from TTS; we'll estimate from step duration later (caller fixes)
    return se_word_lists, ph_word_lists, orig_w_texts


def distribute_timings(step_dur, step_se, step_ph, step_t0_offset):
    def words_from_text(t):
        return [w for w in re.split(r'\s+', t.strip()) if w]

    se_word_lists = [words_from_text(se[2]) for se in step_se]
    ph_word_lists = [words_from_text(ph[2]) for ph in step_ph]
    total = sum(len(x) for x in se_word_lists) or 1

    def assign_groups(target_lists):
        groups = []
        cursor = 0.0
        consumed = 0
        for i, tl in enumerate(target_lists):
            n = len(tl)
            start = cursor
            consumed += n
            end = step_dur if i == len(target_lists)-1 else (consumed / total) * step_dur
            groups.append((start, end))
            cursor = end
        return groups

    se_ranges = assign_groups(se_word_lists)
    ph_ranges = assign_groups(ph_word_lists)

    new_se = []
    for i, se in enumerate(step_se):
        st, en = se_ranges[i] if i < len(se_ranges) else (0.0, step_dur)
        new_se.append([round(st + step_t0_offset, 3), round(en + step_t0_offset, 3), se[2]])

    new_ph = []
    for i, ph in enumerate(step_ph):
        st, en = ph_ranges[i] if i < len(ph_ranges) else (0.0, step_dur)
        new_ph.append([round(st + step_t0_offset, 3), round(en + step_t0_offset, 3), ph[2]])

    # words
    new_w = []
    orig = []
    for ph in step_ph:
        for w in words_from_text(ph[2]):
            orig.append(w)
    if not orig:
        return new_se, new_ph, new_w
    # distribute evenly by char weight
    weights = [max(1, len(w)) for w in orig]
    total_w = sum(weights)
    cursor = 0.0
    for w, wt in zip(orig, weights):
        st = cursor
        en = cursor + (wt/total_w)*step_dur
        new_w.append([round(st+step_t0_offset,3), round(en+step_t0_offset,3), w])
        cursor = en

    return new_se, new_ph, new_w


def main():
    in_tim = sys.argv[1]
    lang = sys.argv[2]          # e.g. en, pt
    preset_voice = sys.argv[3]  # e.g. F3, M1
    out_audio = sys.argv[4]
    out_tim = sys.argv[5]
    gap = float(sys.argv[6]) if len(sys.argv) > 6 else 0.6

    data = json.load(open(in_tim, 'r', encoding='utf-8'))
    tim = data['tim'] if isinstance(data, dict) and 'tim' in data else data
    tmpdir = os.path.join(os.path.dirname(out_audio), '_tmp_vs')
    os.makedirs(tmpdir, exist_ok=True)

    step_files = []
    new_tim = []
    cursor = 0.0

    for idx, step in enumerate(tim):
        text = ' '.join(se[2] for se in step['se']).strip()
        if not text:
            text = ' '.join(ph[2] for ph in step['ph']).strip()
        if not text:
            text = step.get('id', 'step')

        step_wav = os.path.join(tmpdir, f"step_{idx:02d}_{step['id']}.wav")
        print(f"[{idx+1}/{len(tim)}] {step['id']} ...", flush=True)
        try:
            dur = generate_step_wav(text, lang, preset_voice, step_wav)
        except Exception as e:
            print(f"  ERROR: {e}", flush=True)
            dur = 0.0
        if dur <= 0:
            dur = max(1.0, len(text) / 12.0)

        new_se, new_ph, new_w = distribute_timings(dur, step['se'], step['ph'], cursor)
        new_tim.append({'id': step['id'], 't0': round(cursor, 3), 'ph': new_ph, 'se': new_se, 'w': new_w})

        step_files.append(step_wav)
        this_gap = gap if idx < len(tim) - 1 else 0.0
        if this_gap > 0:
            gap_file = os.path.join(tmpdir, f"gap_{idx:02d}.wav")
            subprocess.run([
                'ffmpeg','-y','-f','lavfi','-i','anullsrc=r=44100:cl=mono',
                '-t', str(this_gap), '-c:a','pcm_s16le', gap_file
            ], capture_output=True)
            step_files.append(gap_file)

        cursor += dur + this_gap
        print(f"   dur={dur:.2f}s cursor={cursor:.2f}s", flush=True)

    list_file = os.path.join(tmpdir, 'list.txt')
    with open(list_file, 'w', encoding='utf-8') as f:
        for sf in step_files:
            abs_sf = os.path.abspath(sf).replace('\\','/')
            f.write("file '" + abs_sf.replace("'", "'\\''") + "'\n")

    subprocess.run([
        'ffmpeg','-y','-f','concat','-safe','0','-i', list_file,
        '-ar','44100','-ac','1','-b:a','128k', out_audio
    ], capture_output=True)

    total_dur = get_duration(out_audio)
    out = {'tim': new_tim, 'dur': round(total_dur, 3), 'voice': preset_voice, 'lang': lang, 'gap': gap}
    open(out_tim, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"DONE dur={total_dur:.2f}s -> {out_audio}", flush=True)

if __name__ == '__main__':
    main()
