"""今のモデルの見た目（PY model が書き出した model_out/_composite.png）を、3 倍の絵の座標へ戻して、作業フォルダに cur_model_3x.png として書き出す。

使い方: python cur3x.py <作業フォルダ> [--top N]

髪型・服を描き直したあとのキャラに、帽子や衣装を描き足させるときの見本のもとにする（extras.jobs の ref.from に "cur_model"）。
元の絵（00_base_3x.png）は、描き直す前の髪型・服のままなので、見本にすると、描かせた絵も元の髪型に合わせて描かれる。

--top N: 絵の上に、N 画素（3 倍の絵の画素）の透明な余白を足す（書かなければ 0）。頭頂より上へ大きく出る物（帽子）を描かせるとき、
見本の範囲を、絵の上の端より上まで取れるようにする。余白を足した絵を見本のもとにすると、place で置いた絵も、同じだけ縦に長くなり、
build2.py が、長い分を、絵の上の端より上の物として置く（char.json の pad_top を、その分だけ増やす）。
重ねた絵（_composite.png）には、メガネのレンズ・漫符・隠したレイヤーは入っていない。
"""
import json
import os
import sys

from PIL import Image


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    work = args[0]
    top = int(args[args.index("--top") + 1]) if "--top" in args else 0
    comp = Image.open(os.path.join(work, "model_out", "_composite.png")).convert("RGBA")
    fit = json.load(open(os.path.join(work, "model_out", "model.json"), encoding="utf-8"))["fit"]
    pady = comp.height - 2362                           # _composite.png は、モデルの y = 行 − pad_top（build2.py の OH = 2362）
    W, H = Image.open(os.path.join(work, "00_base_3x.png")).size
    s, ox, oy = float(fit["s"]), float(fit["ox"]), float(fit["oy"])
    # 出力の (x, y) → モデルの (ox + s·x, oy + s·(y − top)) → 重ねた絵の行は、それに pad_top を足した所
    out = comp.transform((W, H + top), Image.AFFINE, (s, 0, ox, 0, s, oy + pady - s * top), resample=Image.BICUBIC)
    res = Image.new("RGBA", out.size, (0, 0, 0, 0))
    res.alpha_composite(out)
    res.save(os.path.join(work, "cur_model_3x.png"))
    print("cur_model_3x.png  大きさ %s  上の余白 %d  絵のある範囲 %s" % (res.size, top, res.getbbox()))


if __name__ == "__main__":
    main()
