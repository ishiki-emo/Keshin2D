# -*- coding: utf-8 -*-
"""palette.py <モデル名> [--colors 8,16,32] [--rows 160] [--exp 笑顔,照れ] [--lab フォルダ] [--compare] [--write キャラ名] [--out フォルダ]

ドット絵の表示（好みに合わせる → 見た目 の「ドット絵にする」）で使う色の組を、pixel-art-lab（https://github.com/ishiki-emo/pixel-art-lab）の
「汎用整理」と同じ手順で、キャラの絵から作る。
ビューアは、ふだん、ドット絵にしたときの画面の色から、色の数だけ選ぶ（色の違いだけで選ぶので、色が少ないと、肌や瞳のような、
面積は小さいが大事な色が、まわりの色に吸われる）。pixel-art-lab は、細部・ふち・小さな目立つ色に重みを付けてから選ぶので、
8 色ほどでも、肌の色・瞳の色が残りやすい（kurage02 の 8 色で、肌が灰色っぽい紫になり、瞳の水色が消えたのが、残った）。

  1. モデルを、白い背景と暗い背景で撮り（regress.py shoot）、2 枚の差から、背景の無い絵にする
  2. ビューアの「ドットの細かさ」と同じマス数（--rows）に縮めて、pixel-art-lab の手順で、色の数ごとに色を選ぶ（palette_lab.cjs。Node を使う）
  3. 色の一覧と、試す URL を出す。--write で、partsgen/chars/<キャラ名>/char.json の "pixel": {"palettes": {…}} に書く
     （pipeline.py model で、model.json へ写る。ビューアは、ドット絵の色の数が、ここにある数のときだけ、この色を使う）

  --colors   作る色の数（, 区切り。2〜64）
  --rows     ドットの細かさ（画面の縦のマス数。ビューアの「ドットの細かさ」と同じにする）
  --exp      ふだんの顔のほかに、色を拾う表情（, 区切り。照れの赤み、ハートの色など、ふだんの顔に無い色を入れたいとき）。
             撮った絵を横に並べた 1 枚から選ぶ
  --lab      pixel-art-lab のフォルダ（core.js と general-core.js がある所）。省略すると、環境変数 PIXEL_ART_LAB、
             それも無ければ、Keshin2D と同じ階層の pixel-art-lab
  --compare  ビューアの自動の色と、作った色で撮り比べた 1 枚（compare.png）を、--out に書く（色の数ごとに、左が自動・右が作った色）
  --write    char.json に書くキャラ名（書く前の char.json と、書いたあとの、そのほかの所が変わらないことを確かめる）
  --out      作業フォルダ（撮った絵・compare.png）。省略すると、一時フォルダを使って、終わったら消す（--compare のときは残す）

例: palette.py chiwa --compare
    palette.py chiwa --colors 8,16 --exp 照れ --write chiwa
"""
import sys, os, json, argparse, shutil, subprocess, tempfile
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True); sys.stderr.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def find_lab(arg):
    for d in (arg, os.environ.get("PIXEL_ART_LAB"), os.path.join(ROOT, "..", "pixel-art-lab")):
        if d and all(os.path.isfile(os.path.join(d, f)) for f in ("core.js", "general-core.js")):
            return os.path.abspath(d)
    sys.exit("pixel-art-lab が見つかりません。次のどれかで、場所を教えてください:\n"
             "  git clone https://github.com/ishiki-emo/pixel-art-lab.git （Keshin2D と同じ階層に置くと、指定しなくてよい）\n"
             "  --lab <フォルダ>  /  環境変数 PIXEL_ART_LAB")


def shoot(model, out, poses):
    """regress.py shoot で撮る（Chrome を使う。撮影の道具を 2 つ同時に走らせない）"""
    q = ";".join("%s=%s" % p for p in poses)
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "regress.py"), "shoot", model, out, "--poses", q],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    miss = [n for n, _ in poses if not os.path.isfile(os.path.join(out, n + ".png"))]
    if r.returncode or miss:
        sys.exit("撮影に失敗しました（%s）\n%s%s" % (", ".join(miss), r.stdout[-2000:], r.stderr[-2000:]))


def matte(wp, dp):
    """白い背景と暗い背景の 2 枚から、背景の無い絵（まっすぐな色 + 不透明度）を作る。
    合成は out = 色・a + 背景・(1 − a)。2 枚の差から a を出し、白い方から色を戻す"""
    w = np.asarray(Image.open(wp).convert("RGB")).astype(np.float32)
    d = np.asarray(Image.open(dp).convert("RGB")).astype(np.float32)
    bw, bd = w[2, 2], d[2, 2]                       # 背景の色（左上の隅）
    a = np.clip(1 - ((w - d) / np.maximum(bw - bd, 1)).mean(axis=2), 0, 1)
    c = np.where(a[..., None] > 0.01, (w - bw * (1 - a[..., None])) / np.maximum(a[..., None], 0.01), 0)
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8), "RGBA")


def write_char(name, pals):
    p = os.path.join(ROOT, "partsgen", "chars", name, "char.json")
    if not os.path.isfile(p):
        sys.exit("char.json がありません: " + p)
    text = open(p, encoding="utf-8").read()
    d = json.loads(text)
    # char.json は、道具が indent=1 で書いた形。同じ形で書き戻せないとき（手で整えた形など）は、書かずに、貼る所を出す
    if json.dumps(d, ensure_ascii=False, indent=1).strip() != text.strip():
        print("char.json の書き方が、道具の形（indent=1）と違うので、書き換えませんでした。次を \"pixel\" に書いてください:")
        print(json.dumps({"palettes": pals}, ensure_ascii=False))
        return
    px = d.get("pixel") if isinstance(d.get("pixel"), dict) else {}
    px["palettes"] = pals
    d["pixel"] = px
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if text.endswith("\n") else ""))
    print("書きました:", os.path.relpath(p, ROOT), "の pixel.palettes（モデルへは pipeline.py model %s で写る）" % name)


def main():
    ap = argparse.ArgumentParser(description="pixel-art-lab の手順で、ドット絵の色の組を作る")
    ap.add_argument("model"); ap.add_argument("--colors", default="8,16,32"); ap.add_argument("--rows", type=int, default=160)
    ap.add_argument("--exp", default=""); ap.add_argument("--lab"); ap.add_argument("--compare", action="store_true")
    ap.add_argument("--write"); ap.add_argument("--out")
    o = ap.parse_args()
    if not os.path.isfile(os.path.join(ROOT, "models", o.model, "model.json")):
        sys.exit("モデルがありません: models/%s/model.json" % o.model)
    counts = sorted({int(x) for x in o.colors.split(",") if x.strip()})
    if not counts or min(counts) < 2 or max(counts) > 64:
        sys.exit("--colors は 2〜64")
    if not 40 <= o.rows <= 480:
        sys.exit("--rows は 40〜480（ビューアの「ドットの細かさ」の範囲）")
    lab = find_lab(o.lab)
    node = shutil.which("node")
    if not node:
        sys.exit("Node（node）が見つかりません。pixel-art-lab の色の選び方を動かすのに使います")
    keep = bool(o.out) or o.compare
    work = os.path.abspath(o.out) if o.out else tempfile.mkdtemp(prefix="palette_")
    os.makedirs(work, exist_ok=True)
    try:
        # 1. 撮る（ふだんの顔と、--exp の表情。白い背景と暗い背景）
        exps = [""] + [e.strip() for e in o.exp.split(",") if e.strip()]
        src = os.path.join(work, "src")
        poses = []
        for i, e in enumerate(exps):
            qe = ("&exp=" + e) if e else ""
            poses += [("w%d" % i, "bg=white&sim=1" + qe), ("d%d" % i, "bg=dark&sim=1" + qe)]
        print("撮影: %d 枚" % len(poses))
        shoot(o.model, src, poses)
        tiles = [matte(os.path.join(src, "w%d.png" % i), os.path.join(src, "d%d.png" % i)) for i in range(len(exps))]
        # 2. ビューアと同じマス数に縮める（画面の縦が --rows マス）。表情は横に並べる
        th, tw = tiles[0].height, tiles[0].width
        h = o.rows; w = max(1, round(o.rows * tw / th))
        mean = Image.new("RGBA", (w * len(tiles), h)); raw = Image.new("RGBA", (w * 4 * len(tiles), h * 4))
        for i, t in enumerate(tiles):
            mean.paste(t.resize((w, h), Image.BOX), (w * i, 0)); raw.paste(t.resize((w * 4, h * 4), Image.BOX), (w * 4 * i, 0))
        mf, rf = os.path.join(work, "mean.bin"), os.path.join(work, "raw.bin")
        open(mf, "wb").write(mean.tobytes()); open(rf, "wb").write(raw.tobytes())
        mean.save(os.path.join(work, "mean.png"))
        r = subprocess.run([node, os.path.join(HERE, "palette_lab.cjs"), lab, mf, rf, str(mean.width), str(h), ",".join(map(str, counts))],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit("pixel-art-lab の色の選び方が、失敗しました\n" + r.stdout + r.stderr)
        pals = {str(k): v for k, v in json.loads(r.stdout).items()}
        # 3. 出す
        print("pixel-art-lab:", lab)
        for k in map(str, counts):
            print("%s 色: %s" % (k, ",".join(pals[k])))
            print("   試す（tools/serve.py の画面の URL の後ろに）: ?model=%s&pixel=%d&pixPal=%s" % (o.model, o.rows, ",".join(c[1:] for c in pals[k])))
        print('char.json の "pixel" に書く物: ' + json.dumps({"palettes": pals}, ensure_ascii=False))
        if o.compare:
            cmp_ = os.path.join(work, "cmp")
            cp = []
            for k in counts:
                cp += [("n%02d_a_auto" % k, "pixel=%d&pixColors=%d&sim=1" % (o.rows, k)),
                       ("n%02d_b_lab" % k, "pixel=%d&pixPal=%s&sim=1" % (o.rows, ",".join(c[1:] for c in pals[str(k)])))]
            print("撮り比べ: %d 枚" % len(cp))
            shoot(o.model, cmp_, cp)
            subprocess.run([sys.executable, "-I", os.path.join(HERE, "regress.py"), "sheet", cmp_, os.path.join(work, "compare.png"), "--cols", "2", "--cell", "800"], check=True)
            print("撮り比べ（左: ビューアの自動の色、右: 作った色。上から色の少ない順）:", os.path.join(work, "compare.png"))
        if o.write:
            write_char(o.write, pals)
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
