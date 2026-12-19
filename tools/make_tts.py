"""index.html에서 게임이 읽어 주는 말을 모아 엣지 TTS로 mp3를 만든다.

- 이미 있는 파일은 다시 만들지 않는다(낱말을 바꾸면 바뀐 것만 새로 만든다).
- 더 이상 쓰지 않는 파일은 지운다.
- audio/index.json: {말: 파일이름} — 게임이 이 목록에 있는 말은 mp3로, 없는 말은 기기 TTS로 읽는다.
"""
import asyncio, hashlib, json, os, re, sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'audio')
VOICE = os.environ.get('TTS_VOICE', 'ko-KR-SunHiNeural')


def clean(t):  # index.html의 say()와 똑같이 다듬어야 이름이 맞는다
    return re.sub('[~—–]', '', t).strip()


def phrases():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    found = re.findall(r"\b[tp]: '([^']+)'", html) + re.findall(r"say\('([^']+)'\)", html)
    found += [m for pair in re.findall(r"say\([^)]*\? '([^']+)' : '([^']+)'\)", html) for m in pair]
    out = []
    for t in map(clean, found):
        if t and t not in out:
            out.append(t)
    return out


def rate(t):  # 모음 한 글자는 길게, 나머지는 조금 천천히
    return '-40%' if re.fullmatch('[아오우이에]!?', t) else '-12%'


def name(t):
    return hashlib.sha1(f'{VOICE}|{rate(t)}|{t}'.encode()).hexdigest()[:12] + '.mp3'


async def main():
    os.makedirs(OUT, exist_ok=True)
    items = {t: name(t) for t in phrases()}
    for t, f in items.items():
        p = os.path.join(OUT, f)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            continue
        for tries in range(3):
            try:
                await edge_tts.Communicate(t, VOICE, rate=rate(t), pitch='+8Hz').save(p)
                print('made', f, t)
                break
            except Exception as e:  # 일시 오류는 다시 시도
                print('retry', t, e, file=sys.stderr)
                await asyncio.sleep(2)
        else:
            if os.path.exists(p):
                os.remove(p)
    keep = {f for f in items.values() if os.path.exists(os.path.join(OUT, f))}
    for f in os.listdir(OUT):
        if f.endswith('.mp3') and f not in keep:
            os.remove(os.path.join(OUT, f))
            print('removed', f)
    manifest = {t: f for t, f in items.items() if f in keep}
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=1, sort_keys=True)
    print(len(manifest), 'of', len(items), 'phrases have audio')


asyncio.run(main())
