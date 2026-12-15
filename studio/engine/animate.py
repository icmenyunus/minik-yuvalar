"""Avel acting for template videos: plan["acts"] → per-frame puppet poses, synced to the voice.

act = {"p": 1..7 (paragraph), "at": "anchor word", "do": GESTURE, "dur": seconds, "face": EXPR, "prop": true}
- Avel only lip-syncs his own line (paragraph 1, after "diyo ki"); elsewhere he reacts.
- "prop": true puts the hook prop in Avel's hand (show / drink / hold)."""
import math
import os
import re
import subprocess

from PIL import Image

import puppet as pp
import rig

SCENE_FACE = {"hook": "smug", "olum": "scared", "fact": "neutral", "rule": "neutral", "final": "smug"}
HOLD = dict(at=(488, 540), hand="fist", prop_off=(0, -58), prop_front=True)  # prop held at the side, in front of the sleeve


def _norm(w):
    return re.sub(r"[^\wçğıöşü]", "", w.replace("I", "ı").replace("İ", "i").lower())


def default_acts(plan, TL):
    """sensible acting for plans written before acts existed"""
    P = len(TL.ranges)
    acts = []
    if plan.get("hook_prop"):
        acts.append({"p": 1, "at": None, "do": "hold", "prop": True, "dur": 2.0})
    acts.append({"p": 1, "at": "diyo", "do": "show" if plan.get("hook_prop") else "explain", "prop": bool(plan.get("hook_prop")), "dur": 3.0,
                 "face": plan.get("hook_face", "smug")})
    acts.append({"p": 2, "at": "olum", "do": "scared", "dur": 1.8, "face": "scared"})  # [CHANGED] Avel gets told off
    facts = plan.get("facts", [])
    for n, f in enumerate(facts[:3]):
        if not f.get("prop"):
            acts.append({"p": 3 + n, "at": None, "do": ["think", "explain", "shrug"][n % 3], "dur": 2.5})
    rule_p = next((i for i in range(2, P - 1) if _norm(TL.paras[i][0]).startswith("kural")), None)
    if rule_p is not None:
        acts.append({"p": rule_p + 1, "at": "kural", "do": "point_up", "dur": 2.2, "face": "idea"})
    acts.append({"p": P, "at": None, "do": "arms_cross", "dur": 2.5, "face": "smug"})
    return acts


class Actor:
    def __init__(self, plan, TL, words, voice, work):
        self.TL, self.words = TL, words
        wav = os.path.join(work, "voice_mono.wav")
        try:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-ac", "1", "-ar", "44100", wav], check=True)
            self.mouth = rig.loudness_track(wav)
        except Exception:  # noqa: BLE001  # [FIX] previews without a real voice: no lip flap instead of a crash
            self.mouth = []
        # Avel's own line: words after "diyo ki" in paragraph 1
        a, b = TL.ranges[0]
        self.talk = None
        for i in range(a, b - 1):
            if _norm(words[i][2]).startswith("diyo") and _norm(words[i + 1][2]).startswith("ki"):
                self.talk = (words[min(i + 2, b - 1)][0], words[b - 1][1])
                break
        # hook prop in hand?
        self.prop = None
        self.acts = []
        acts = plan.get("acts") or default_acts(plan, TL)  # [CHANGED] older plans without acts still get acting
        for a_ in acts:
            name = a_.get("do")
            if name not in pp.GESTURES:
                continue
            p = int(a_.get("p", 1)) - 1
            if not 0 <= p < len(TL.ranges):
                continue
            t0 = TL.anchor(p, a_.get("at"), 0.1)
            self.acts.append(dict(t0=t0, dur=float(a_.get("dur", 2.0)), do=name, face=a_.get("face"), prop=bool(a_.get("prop")), p=p,
                                  item=a_.get("item")))  # [CHANGED] item: a named hand prop (coat, phone_pb, keys)
        self.acts.sort(key=lambda x: x["t0"])
        # [CHANGED] Avel moves from the very first frame (most viewers swipe within the first second)
        first = next((a_ for a_ in self.acts if a_["p"] == 0), None)
        if first is None or first["t0"] > 1.2:
            lead = first["t0"] if first else 2.0
            self.acts.insert(0, dict(t0=0.0, dur=max(0.8, lead), do="explain", face=None, prop=False, p=0))
        else:
            first["dur"] += first["t0"]
            first["t0"] = 0.0
        for i, a_ in enumerate(self.acts):  # an act ends when the next one starts
            if i + 1 < len(self.acts):
                a_["dur"] = max(0.6, min(a_["dur"], self.acts[i + 1]["t0"] - a_["t0"]))
        self.holds_prop = any(a_["prop"] for a_ in self.acts if a_["p"] == 0)
        self.outfits = sorted((TL.anchor(int(o.get("p", 1)) - 1, o.get("at"), 0.1), o.get("wear")) for o in plan.get("outfit", []) or []
                              if 0 <= int(o.get("p", 1)) - 1 < len(TL.ranges))  # [CHANGED] [{"p", "at", "wear": "coat"}] from then on

    def set_prop(self, img):
        if img is None:
            return
        k = 250 / max(img.width, img.height)  # prop ~210 cut px in Avel's hand
        self.prop = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)

    twos = False  # [CHANGED] hand-drawn feel: Avel holds each pose for 2 frames (12 poses / s); the camera stays smooth

    def pose(self, t, kind, face=None):
        if self.twos:
            t = math.floor(t * 12) / 12
        p = {"expr": face or SCENE_FACE.get(kind, "neutral"), "blink": rig.blink_at(t)}
        if kind == "hook" and self.talk and self.talk[0] <= t <= self.talk[1]:
            i = int(t * 30)
            p["talk"] = float(self.mouth[i]) if i < len(self.mouth) else 0.0
        base = {}
        if kind == "hook" and self.holds_prop and self.prop is not None:
            base["R"] = dict(HOLD, prop=self.prop)
        for a in self.acts:
            if a["t0"] <= t < a["t0"] + a["dur"]:
                pr_ = pp.item(a["item"]) if a.get("item") else (self.prop if a["prop"] else None)
                g = pp.gesture(a["do"], t - a["t0"], a["dur"], prop=pr_, base=base)
                if pr_ is not None and a.get("item"):  # gestures that don't place a prop: hold it in the right hand
                    g.setdefault("R", dict(at=(452, 600), hand="fist"))
                    if g["R"].get("prop") is None and a["do"] not in ("wear_coat", "plug_phone"):
                        g["R"] = dict(g["R"], prop=pr_, prop_off=(0, -58), prop_front=True, hand="fist")
                talk = p.get("talk")
                p.update(g)
                if talk is not None:
                    p["talk"] = talk
                if a["face"] in pp.EXPR and (t - a["t0"]) > 0.15:
                    p["expr"] = a["face"]
                return p
        p.update(base)
        return p

    # -- drawing helpers matching the old avel_full / avel_close placements
    def wearing(self, t):
        w = None
        for t0, name in getattr(self, "outfits", []):
            if t >= t0:
                w = name
        return w

    def full(self, cv, t, kind, cx, bottom, h, dy=0.0, face=None):
        p = self.pose(t, kind, face)
        hop = p.pop("hop", 0); sq = p.pop("squash", 0); p.pop("walk", None)
        sc = h / 1049
        pp.place(cv, pp.recolor(pp.draw(p), self.wearing(t)), cx, bottom + dy, sc, hop=hop * sc, squash=sq)  # [CHANGED] outfit

    def close(self, cv, t, kind, cx, top, scale, face=None):
        p = self.pose(t, kind, face)
        for k in ("hop", "squash", "walk"):
            p.pop(k, None)
        img = pp.draw(p)
        c = img.crop((0, 0, img.width, pp.TOP + 620))
        c = c.resize((int(c.width * scale), int(c.height * scale)), Image.BILINEAR)
        pp._safe(cv, c, int(cx - pp.ANCHOR[0] * scale), int(top - pp.TOP * scale))
