#!/usr/bin/env python3
"""Monta a linha do tempo de cada episódio a partir da narração.

1. Converte cada fala (mp3 do Fish Audio) em wav 48 kHz mono, sem silêncio nas pontas.
2. Mede a duração real de cada fala e distribui as cenas: a cena dura o tempo das
   suas falas + respiro, e a próxima entra com uma transição de T quadros.
3. Calcula os "beats" de cada cena (quando cada elemento entra) como frações da fala
   que o descreve — a mensagem do chat entra quando o narrador fala dela, o carimbo
   entra quando ele dá o veredito etc.
4. Grava remotion/src/series/timelines.json, lido pelo Remotion (animação + legendas)
   e por mixagem.py (trilha, efeitos e voz nos mesmos quadros).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERIES = json.loads((HERE / "series.json").read_text())
OUT = HERE.parent / "remotion/src/series/timelines.json"
FPS = 30
T = 14  # transition length (frames)
LEAD, LEAD_FIRST, GAP, TAIL, CTA_HOLD = 0.42, 0.25, 0.28, 0.55, 2.4


def to_wav(mp3: Path, wav: Path) -> float:
    af = (
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", af, "-ac", "1", "-ar", "48000", str(wav)], check=True)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True, check=True)
    return float(out.stdout)


def beats_for(kind: str, props: dict, L: list[dict]) -> tuple[dict, list]:
    """Return {name: local_frame} and [(name, sfx)] for one scene."""
    def B(i: int, frac: float) -> int:
        return round(L[i]["at"] + frac * L[i]["dur"])

    b: dict[str, int] = {}
    fx: list[tuple[str, str]] = []
    if kind in ("hook", "stats", "countdown"):
        b["title"] = max(2, L[0]["at"] - 6)
        fx.append(("title", "hit"))
    if kind == "contrast":
        b["a"], b["b"] = B(0, 0.0), B(0, props.get("bAt", 0.55))
        fx += [("a", "pop"), ("b", "flip")]
    elif kind == "chat":
        for k, m in enumerate(props["msgs"]):
            t = B(m["line"], m["at"])
            b[f"msg{k}"] = t
            if m["who"] == "bot":
                b[f"typing{k}"] = max(0, t - 16)
                fx.append((f"typing{k}", "typing"))
                fx.append((f"msg{k}", "receive"))
            else:
                fx.append((f"msg{k}", "send"))
        v = props["verdict"]
        b["verdict"] = B(v["line"], v["at"])
        fx.append(("verdict", "stamp_ok" if v["ok"] else "stamp_bad"))
    elif kind == "handoff":
        b["ask"], b["toggle"], b["human"] = B(0, 0.38), B(0, 0.62), B(0, 0.82)
        fx += [("ask", "send"), ("toggle", "toggle"), ("human", "receive")]
    elif kind == "quote":
        b["text"] = B(0, 0.0)
        fx.append(("text", "soft"))
    elif kind == "cta":
        b["q"] = B(0, 0.0)
        n = len(props.get("checks", []))
        for k in range(n):
            b[f"check{k}"] = B(0, 0.12 + 0.62 * k / max(1, n))
            fx.append((f"check{k}", "check"))
        b["card"] = B(0, 0.55 if n else 0.35)
        b["comment"] = B(0, 0.85)
        fx += [("card", "pop"), ("comment", "send")]
    elif kind == "compare":
        b["a"], b["vs"], b["b"] = B(0, 0.05), max(B(0, 0.95), L[1]["at"] - 8), B(1, 0.0)
        fx += [("a", "pop"), ("vs", "hit"), ("b", "pop")]
    elif kind == "docswap":
        b["strike"], b["new"], b["answer"], b["done"] = B(0, 0.2), B(0, 0.32), B(0, 0.55), B(0, 0.78)
        fx += [("strike", "scratch"), ("new", "type"), ("answer", "receive"), ("done", "check")]
    elif kind == "rule":
        b["r0"], b["r1"] = B(0, 0.04), B(0, 0.5)
        fx += [("r0", "pop"), ("r1", "pop")]
    elif kind == "stats":
        b["n0"], b["n1"], b["n2"] = B(0, 0.0), B(0, 0.3), B(0, 0.64)
        fx += [("n0", "count"), ("n1", "count"), ("n2", "count")]
    elif kind == "tenants":
        b["boxes"], b["lock"], b["block"] = B(0, 0.05), B(0, 0.55), B(0, 0.74)
        fx += [("boxes", "pop"), ("lock", "lock"), ("block", "stamp_bad")]
    elif kind == "code":
        b["type0"], b["type1"], b["hl"], b["note"] = B(0, 0.02), B(0, 0.55), B(0, 0.64), B(0, 0.78)
        fx += [("type0", "typing_long"), ("hl", "hit"), ("note", "pop")]
    elif kind == "bento":
        for k in range(len(props["items"])):
            b[f"i{k}"] = B(0, 0.22 + 0.17 * k)
            fx.append((f"i{k}", "pop"))
    elif kind == "countdown":
        b["flip"] = B(0, 0.42)
        fx.append(("flip", "flip_big"))
    elif kind == "router":
        b["flow"], b["big"] = B(0, 0.36), B(0, 0.72)
        fx += [("flow", "flow"), ("big", "hit")]
    elif kind == "compress":
        b["squash"], b["meter"] = B(0, 0.5), B(0, 0.62)
        fx += [("squash", "squash"), ("meter", "check")]
    elif kind == "cache":
        b["first"], b["second"], b["hit"] = B(0, 0.36), B(0, 0.6), B(0, 0.68)
        fx += [("first", "send"), ("second", "send"), ("hit", "zap")]
    elif kind == "lesson":
        b["title"], b["v"], b["v2"] = max(2, L[0]["at"] - 4), B(0, 0.3), B(0, 0.65)
        fx += [("title", "hit"), ("v", "pop"), ("v2", "check")]
    return b, fx


def build() -> dict:
    result = {"fps": FPS, "T": T, "videos": {}}
    for v in SERIES["videos"]:
        slug = v["slug"]
        adir = HERE / "audio" / slug
        durs = {lid: to_wav(adir / f"{lid}.mp3", adir / f"{lid}.wav") for lid in v["lines"]}
        scenes, t_abs = [], 0  # t_abs = absolute start frame of the current scene
        captions, voice, events = [], [], []
        for si, sc in enumerate(v["scenes"]):
            lead = LEAD_FIRST if si == 0 else LEAD
            cur = lead * FPS
            L = []
            for lid in sc["lines"]:
                d = durs[lid] * FPS
                L.append({"id": lid, "at": round(cur), "dur": round(d), "caption": v["lines"][lid]["caption"]})
                cur += d + GAP * FPS
            cur -= GAP * FPS
            is_last = si == len(v["scenes"]) - 1
            dur = round(cur + (CTA_HOLD if is_last else TAIL) * FPS)
            if not is_last:
                dur += T  # the next scene overlaps by T frames
            beats, fx = beats_for(sc["type"], sc.get("props", {}), L)
            scenes.append({"type": sc["type"], "dur": dur, "transition": sc.get("transition"), "props": sc.get("props", {}), "lines": L, "beats": beats})
            for l in L:
                captions.append({"from": t_abs + l["at"], "to": t_abs + l["at"] + l["dur"], "text": l["caption"]})
                voice.append({"file": f"{slug}/{l['id']}.wav", "at": (t_abs + l["at"]) / FPS})
            for name, kind in fx:
                if name in beats:
                    events.append({"t": (t_abs + beats[name]) / FPS, "kind": kind})
            if not is_last:
                events.append({"t": (t_abs + dur - T) / FPS, "kind": "tr_" + (v["scenes"][si + 1].get("transition") or "slide"), "dur": T / FPS})
            t_abs += dur - (0 if is_last else T)
        total = t_abs
        events.sort(key=lambda e: e["t"])
        result["videos"][slug] = {
            "slug": slug, "ep": v["ep"], "theme": v["theme"], "music": v["music"], "post": v["post"],
            "total": total, "scenes": scenes, "captions": captions, "voice": voice, "events": events,
            "sceneStarts": [sum(s["dur"] for s in scenes[:i]) - T * i for i in range(len(scenes))],
        }
        print(f"{slug}: {total / FPS:5.1f}s · {len(scenes)} cenas · {len(events)} eventos de som")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    return result


if __name__ == "__main__":
    build()
