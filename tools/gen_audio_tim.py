import asyncio, json, os, re, sys, subprocess, math
import edge_tts

# Usage: py gen_audio_tim.py <input_tim.json> <lang> <voice> <out_audio.mp3> <out_tim.json>
# lang: en or pt

def normalize_word(w):
    return re.sub(r"[^a-z0-9']+", '', w.lower())

async def generate_step_audio(text, voice, out_mp3):
    """Generate audio for a text and return (word_boundaries, duration_seconds)."""
    communicate = edge_tts.Communicate(text, voice, boundary='WordBoundary')
    audio_chunks = []
    words = []
    async for chunk in communicate.stream():
        if chunk['type'] == 'audio':
            audio_chunks.append(chunk['data'])
        elif chunk['type'] == 'WordBoundary':
            # offset and duration are in 100-nanosecond units
            start = chunk['offset'] / 10_000_000
            dur = chunk['duration'] / 10_000_000
            words.append({
                'text': chunk['text'],
                'start': start,
                'end': start + dur,
            })
    with open(out_mp3, 'wb') as f:
        for c in audio_chunks:
            f.write(c)
    # get actual duration via ffprobe
    dur_s = get_duration(out_mp3)
    return words, dur_s

def get_duration(path):
    r = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', path
    ], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except:
        return 0.0

def split_words_to_structure(step_words, step_se, step_ph, step_t0_offset):
    """
    Map flat word boundaries to the original se/ph/w structure.
    step_words: [{text,start,end}] from TTS (absolute within step audio)
    step_se: original sentences [[s,e,text], ...]
    step_ph: original phrases [[s,e,text], ...]
    Returns (new_se, new_ph, new_w)
    """
    # Build target word lists for sentences and phrases
    def words_from_text(t):
        return [w for w in re.split(r'\s+', t.strip()) if w]

    # Flatten TTS words
    tts = list(step_words)
    
    # If no TTS words, fall back to proportional distribution
    if not tts:
        # shouldn't happen, but be safe
        return step_se, step_ph, []

    # Map TTS words onto sentence words in order
    # Build a flat list of sentence word slots
    se_word_lists = [words_from_text(se[2]) for se in step_se]
    ph_word_lists = [words_from_text(ph[2]) for ph in step_ph]
    
    total_se_words = sum(len(x) for x in se_word_lists) or 1
    total_tts = len(tts)
    
    # Simple sequential alignment by proportional index
    def align_to_targets(target_lists, tts_words):
        """Distribute tts_words across target_lists proportionally."""
        result = []
        tts_idx = 0
        total_target = sum(len(tl) for tl in target_lists)
        consumed = 0
        for tl in target_lists:
            n = len(tl)
            # how many tts words correspond to this group
            if total_target == 0:
                take = 0
            else:
                # proportionate
                end_consumed = consumed + n
                # map to tts indices
                start_tts = int(round(consumed / total_target * total_tts))
                end_tts = int(round(end_consumed / total_target * total_tts))
                take = max(0, end_tts - start_tts)
            group = tts_words[start_tts:end_tts] if total_target > 0 else []
            result.append(group)
            consumed += n
        # ensure last group gets remainder
        if result:
            # fix any gap at end
            last_end = int(round(sum(len(tl) for tl in target_lists) / max(1,total_target) * total_tts))
            # re-do more robustly
            pass
        return result

    # Better alignment: walk through tts words and assign to sentence/phrase buckets
    def assign_words(target_lists, tts_words):
        total_target = sum(len(tl) for tl in target_lists)
        if total_target == 0:
            return [[] for _ in target_lists]
        groups = []
        cursor = 0
        consumed_target = 0
        for i, tl in enumerate(target_lists):
            consumed_target += len(tl)
            if i == len(target_lists) - 1:
                end = len(tts_words)
            else:
                end = int(round(consumed_target / total_target * len(tts_words)))
            end = max(cursor, min(end, len(tts_words)))
            groups.append(tts_words[cursor:end])
            cursor = end
        # if anything left
        if cursor < len(tts_words) and groups:
            groups[-1] = groups[-1] + tts_words[cursor:]
        return groups

    se_groups = assign_words(se_word_lists, tts)
    ph_groups = assign_words(ph_word_lists, tts)

    def group_timing(group, fallback_start, fallback_end):
        if group:
            return group[0]['start'], group[-1]['end']
        return fallback_start, fallback_end

    # build new se
    new_se = []
    for i, se in enumerate(step_se):
        g = se_groups[i]
        st, en = group_timing(g, 0.0, 0.0)
        new_se.append([round(st + step_t0_offset, 3), round(en + step_t0_offset, 3), se[2]])

    # build new ph
    new_ph = []
    for i, ph in enumerate(step_ph):
        g = ph_groups[i]
        st, en = group_timing(g, 0.0, 0.0)
        new_ph.append([round(st + step_t0_offset, 3), round(en + step_t0_offset, 3), ph[2]])

    # build new w from tts words, but use original text tokens as the "display" words
    # map sequentially
    orig_w_texts = []
    for ph in step_ph:
        for w in words_from_text(ph[2]):
            orig_w_texts.append(w)
    # if counts differ, align proportionally
    new_w = []
    if len(orig_w_texts) == 0:
        for tw in tts:
            new_w.append([round(tw['start']+step_t0_offset,3), round(tw['end']+step_t0_offset,3), tw['text']])
    else:
        # assign tts words to original word slots
        groups = assign_words([[x] for x in orig_w_texts], tts)
        for i, (orig_text, g) in enumerate(zip(orig_w_texts, groups)):
            if g:
                st = g[0]['start']
                en = g[-1]['end']
            else:
                # interpolate
                frac = i / max(1, len(orig_w_texts))
                st = frac * (tts[-1]['end'] if tts else 0)
                en = st
            new_w.append([round(st+step_t0_offset,3), round(en+step_t0_offset,3), orig_text])

    # fix zero timings by interpolation
    def fix_zeros(entries, dur):
        # entries are [start,end,text]
        # simple pass: if start==end==0 fill from neighbors
        n = len(entries)
        for i,e in enumerate(entries):
            if e[0] == 0.0 and e[1] == 0.0 and n>1:
                # find prev/next nonzero
                prev = None
                for j in range(i-1,-1,-1):
                    if entries[j][1] > 0: prev = entries[j][1]; break
                nxt = None
                for j in range(i+1,n):
                    if entries[j][0] > 0: nxt = entries[j][0]; break
                if prev is None: prev = step_t0_offset
                if nxt is None: nxt = step_t0_offset + dur
                span = max(0.1, (nxt-prev) / max(1,(i+1)))
                e[0] = round(prev,3); e[1] = round(min(nxt, prev+span),3)
        return entries

    new_se = fix_zeros(new_se, 0)
    new_ph = fix_zeros(new_ph, 0)

    return new_se, new_ph, new_w

async def main():
    in_tim = sys.argv[1]
    voice = sys.argv[2]
    out_audio = sys.argv[3]
    out_tim = sys.argv[4]
    gap = float(sys.argv[5]) if len(sys.argv) > 5 else 0.35  # silence gap between steps

    data = json.load(open(in_tim, 'r', encoding='utf-8'))
    tim = data['tim'] if isinstance(data, dict) and 'tim' in data else data
    tmpdir = os.path.join(os.path.dirname(out_audio), '_tmp_tts')
    os.makedirs(tmpdir, exist_ok=True)

    step_files = []
    new_tim = []
    cursor = 0.0  # absolute time

    for idx, step in enumerate(tim):
        # build text for this step
        # use sentence texts joined
        text = ' '.join(se[2] for se in step['se']).strip()
        if not text:
            text = ' '.join(ph[2] for ph in step['ph']).strip()
        if not text:
            text = step.get('id','step')
        # TTS-only pronunciation fixes (keep original text in tim/captions)
        tts_text = text
        tts_text = tts_text.replace('\u00e1gua', 'agua').replace('\u00c1gua', 'Agua')
        tts_text = tts_text.replace('\u00e0gua', 'agua').replace('\u00c0gua', 'Agua')
        tts_text = tts_text.replace('\u00e2gua', 'agua').replace('\u00c2gua', 'Agua')
        tts_text = tts_text.replace('\u00e3gua', 'agua').replace('\u00c3gua', 'Agua')

        step_mp3 = os.path.join(tmpdir, f"step_{idx:02d}_{step['id']}.mp3")
        print(f"[{idx+1}/{len(tim)}] {step['id']} ...", flush=True)
        words, dur = await generate_step_audio(tts_text, voice, step_mp3)
        if dur <= 0:
            dur = max(1.0, len(text) / 12.0)

        new_se, new_ph, new_w = split_words_to_structure(words, step['se'], step['ph'], cursor)

        new_step = {
            'id': step['id'],
            't0': round(cursor, 3),
            'ph': new_ph,
            'se': new_se,
            'w': new_w,
        }
        new_tim.append(new_step)

        step_files.append(step_mp3)
        # pad with gap (except after last step)
        this_gap = gap if idx < len(tim) - 1 else 0.0
        if this_gap > 0:
            gap_file = os.path.join(tmpdir, f"gap_{idx:02d}.mp3")
            subprocess.run([
                'ffmpeg','-y','-f','lavfi','-i','anullsrc=r=24000:cl=mono',
                '-t', str(this_gap), '-c:a','libmp3lame','-b:a','48k', gap_file
            ], capture_output=True)
            step_files.append(gap_file)

        cursor += dur + this_gap
        print(f"   dur={dur:.2f}s cursor={cursor:.2f}s words={len(words)}", flush=True)

    # concatenate all
    list_file = os.path.join(tmpdir, 'list.txt')
    with open(list_file, 'w', encoding='utf-8') as f:
        for sf in step_files:
            abs_sf = os.path.abspath(sf).replace('\\','/')
            f.write("file '" + abs_sf.replace("'", "'\\''") + "'\n")

    subprocess.run([
        'ffmpeg','-y','-f','concat','-safe','0','-i', list_file,
        '-c:a','libmp3lame','-b:a','128k', out_audio
    ], capture_output=True)

    total_dur = get_duration(out_audio)
    # fix step t0s last? no, we already set them

    out = {
        'tim': new_tim,
        'dur': round(total_dur, 3),
        'voice': voice,
        'gap': gap,
    }
    open(out_tim, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"DONE dur={total_dur:.2f}s -> {out_audio}", flush=True)

if __name__ == '__main__':
    asyncio.run(main())
