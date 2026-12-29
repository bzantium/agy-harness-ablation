"""Photoreal cover candidates (owner request 2026-12-29): the Gemini sparkle held in a harness frame
shaped like the Antigravity arch, taken apart on a bench, with one small recovery piece still attached
and lit. The marks are the products' logos, used as motifs for this cover only (owner exception);
no words, letters or numbers. One generateContent call per variant to gemini-nano-banana-2.1 at 16:9,
2K, with the key from the environment (never printed). Prices as in the 4-bit series' cover_ai.py:
input USD 1.50 per 1M tokens, text/thinking output 7.50, image output 30. Budget USD 1.00 total,
outside the experiment cap; each call goes to docs/figures/cover/ai/ledger.jsonl and archive/research-post/journal.md.

    python analysis/cover_ai.py VARIANT [VARIANT ...]     # variants: bench, macro, flatlay, net
    python analysis/cover_ai.py sheet                     # candidates and contact sheet
"""
import base64, json, os, pathlib, sys, time, urllib.request

MODEL = "gemini-nano-banana-2.1"
P_IN, P_TXT, P_IMG = 1.50e-6, 7.50e-6, 30e-6
WORST, BUDGET = 0.12, 1.00
OUT = pathlib.Path("docs/figures/cover/ai")
LEDGER = OUT / "ledger.jsonl"

SPARKLE = ("a palm-sized four-pointed sparkle star with smooth concave curved sides, like the Gemini logo, "
           "made of polished glass that glows softly from inside with a smooth gradient: mostly bright blue, "
           "shading to violet, with small touches of red, yellow and green at its four tips")
ARCH = ("a frame shaped like the Google Antigravity logo: a single smooth rounded arch, like a capital A with "
        "no crossbar and curved legs, made of thick glossy enamelled metal in a smooth rainbow gradient "
        "running along the arch (blue, green, yellow, red)")
RULES = ("Photorealistic editorial product photograph, 16:9. Absolutely no text, no letters, no numbers, no "
         "labels, no logos other than the two shapes described, no writing on the book covers, no screens. ")

SCENE = {
    "bench": (f"On a dark oiled walnut workbench against a deep charcoal-grey workshop wall, {ARCH} stands "
              f"upright and is half taken apart: {SPARKLE} hangs in the middle of the arch. Removed pieces of "
              "the frame lie at the far end of the bench beside a thick closed manual with a plain blank "
              "cover and a few extra boxy modules with cables, clearly set aside and unused, in cool dim "
              "light. Only one small part is still attached: a little curved brass cradle under the "
              "sparkle, ready to catch it, lit by a single warm lamp. Shallow depth of field, the cradle and "
              "sparkle in sharp focus."),
    "macro": (f"Close-up macro photograph. {SPARKLE} is held by one small curved brass cradle, the only part "
              f"still attached to the leg of {ARCH}, which is out of focus behind it. The cradle and sparkle "
              "are in crisp focus and lit by warm light from the side; everything else is soft and dim: "
              "in the blurred background a thick closed manual with a blank cover and a few loose boxy "
              "modules lie set aside. Near-black deep navy background, strong bokeh."),
    "flatlay": (f"Top-down flat lay on a pale grey concrete surface, soft cool overcast light. In the centre, "
                f"{SPARKLE} rests in one small curved brass cradle, the only piece still in use, lit by a "
                f"warm spot of light. Around it, neatly laid out in rows like a disassembled kit, are the "
                f"pieces of {ARCH} taken apart into segments, a thick closed manual with a plain blank "
                "cover, and several extra boxy modules with coiled cables, all set aside, plain and slightly "
                "desaturated."),
    "net": (f"A dark deep-teal studio backdrop. {ARCH} is mostly dismantled: one leg stands, the other "
            f"pieces lie on the table with a thick closed manual with a blank cover and several unused boxy "
            f"modules, all in soft shadow. {SPARKLE} floats in the air where the arch used to be, and just "
            "beneath it hangs one small taut safety net strung from the standing leg, the only part still in "
            "use, lit by a warm spotlight. Calm, precise, shallow depth of field."),
}


def spent():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines() if l.strip())


def cost(u):
    img = sum(x.get("tokenCount", 0) for x in u.get("candidatesTokensDetails", []) if x.get("modality") == "IMAGE")
    txt = max(0, u.get("candidatesTokenCount", 0) - img) + u.get("thoughtsTokenCount", 0)
    return round(u.get("promptTokenCount", 0) * P_IN + img * P_IMG + txt * P_TXT, 5), \
        {"prompt": u.get("promptTokenCount", 0), "image": img, "text_thinking": txt}


def call(variant):
    if spent() + WORST > BUDGET:
        sys.exit(f"budget: spent {spent():.3f}, one more call could pass {BUDGET}")
    body = {"contents": [{"parts": [{"text": RULES + SCENE[variant]}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    t0 = time.time(); err = None; img = None; u = {}
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=240).read())
        u = d.get("usageMetadata", {})
        for p in (d.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
            if "inlineData" in p:
                img = base64.b64decode(p["inlineData"]["data"])
    except Exception as e:
        err = type(e).__name__ + (f" {e.code}" if hasattr(e, "code") else "")
    usd, tok = cost(u) if u else (WORST, {})
    n = len(LEDGER.read_text().splitlines()) + 1 if LEDGER.exists() else 1
    path = OUT / f"plate-{variant}-{n}.png" if img else None
    if img:
        path.write_bytes(img)
    rec = {"n": n, "variant": variant, "model": MODEL, "size": "2K 16:9", "usd": usd, "tokens": tok,
           "seconds": round(time.time() - t0, 1), "file": str(path) if path else None, "error": err,
           "date": time.strftime("%Y-%m-%d %H:%M")}
    with LEDGER.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), f"total {spent():.4f}")


def sheet():
    """Resize the plates to 1600x900 candidates and put them on one contact sheet with card thumbnails."""
    import plotkit as pk
    from PIL import Image
    paths = []
    for name in ("bench-1", "macro-2", "flatlay-3", "net-4"):
        dst = OUT / f"cover-{name.split('-')[0]}.jpg"
        Image.open(OUT / f"plate-{name}.png").convert("RGB").resize((1600, 900), Image.LANCZOS).save(dst, quality=90)
        paths.append(str(dst))
    return pk.contact_sheet(paths, OUT / "sheet.png",
                            title="Taking Apart Google's Agent Harness: Gemini Needs the Recovery Turn, Not the Manual")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        print(sheet())
    else:
        for v in sys.argv[1:]:
            call(v)
