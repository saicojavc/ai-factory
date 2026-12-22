#!/usr/bin/env python3
"""QR artístico con ControlNet QR Monster (local) + refuerzo verificado.

Uso:
  python qr_art_local.py --url https://ejemplo.com \
      --prompt "flat vector illustration of a developer desk, android robot, terracotta palette" \
      --scale 1.85 --out ~/Documents/qr-art.png

Dependencias:
  pip install torch --index-url https://download.pytorch.org/whl/cpu
  pip install diffusers transformers accelerate safetensors segno pillow numpy zxing-cpp

Genera el PNG final SOLO si decodifica; si no, deja el arte crudo y sale con código 1.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import segno
import zxingcpp
from PIL import Image, ImageFilter


def qr_control(url: str, lado: int = 512) -> Image.Image:
    """QR limpio que guía al modelo: corrección H, margen 4, negro sobre blanco."""
    q = segno.make(url, error="h")
    tmp = Path("/tmp/_qr_control.png")
    q.save(str(tmp), scale=max(1, lado // (len(q.matrix) + 8)), border=4,
           dark="black", light="white")
    return Image.open(tmp).convert("RGB").resize((lado, lado), Image.LANCZOS)


def generar(url: str, prompt: str, escala: float, pasos: int, semilla: int, lado: int = 512) -> Image.Image:
    import torch
    from diffusers import (ControlNetModel, StableDiffusionControlNetPipeline,
                           UniPCMultistepScheduler)

    cn = ControlNetModel.from_pretrained(
        "monster-labs/control_v1p_sd15_qrcode_monster", torch_dtype=torch.float32)
    pipe = StableDiffusionControlNetPipeline.from_pretrained(
        "stable-diffusion-v1-5/stable-diffusion-v1-5", controlnet=cn,
        safety_checker=None, torch_dtype=torch.float32)
    pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
    return pipe(
        prompt=prompt,
        negative_prompt="blurry, readable words, letters, watermark, signature, low contrast",
        image=qr_control(url, lado), num_inference_steps=pasos, guidance_scale=7.0,
        controlnet_conditioning_scale=escala,
        generator=torch.Generator("cpu").manual_seed(semilla),
    ).images[0]


def mascara(url: str, W: int, H: int):
    q = segno.make(url, error="h")
    qr = q.matrix
    n = len(qr)
    borde = 4
    celda = W / (n + 2 * borde)
    m = np.ones((H, W), dtype=np.float32) * 255
    for y in range(n):
        for x in range(n):
            if qr[y][x]:
                y0, y1 = int((y + borde) * celda), int((y + borde + 1) * celda)
                x0, x1 = int((x + borde) * celda), int((x + borde + 1) * celda)
                m[y0:y1, x0:x1] = 0
    suave = Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(celda * 0.10))
    return np.asarray(suave).astype(np.float32) / 255.0


def leer(path: Path) -> str | None:
    r = zxingcpp.read_barcode(Image.open(path))
    return r.text if r else None


def reforzar(art: Image.Image, url: str, base: Path, alfas=(0.30, 0.38, 0.46, 0.55)):
    """Devuelve (ruta, alfa) del primer refuerzo que decodifica, o (None, None)."""
    W, H = art.size
    a = np.asarray(art).astype(np.float32)
    m = mascara(url, W, H)
    for alfa in alfas:
        out = np.clip(a * (1 - alfa) + (m[..., None] * 255.0) * alfa, 0, 255).astype(np.uint8)
        p = base.with_name(f"{base.stem}_a{int(alfa * 100)}{base.suffix}")
        Image.fromarray(out).save(p)
        if leer(p) == url:
            return p, alfa
        p.unlink(missing_ok=True)
    return None, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--scale", type=float, default=1.85,
                    help="fuerza de control; <2.0 arte legible, >=2.5 escanea pero pierde arte")
    ap.add_argument("--steps", type=int, default=26)
    ap.add_argument("--seed", type=int, default=21)
    ap.add_argument("--out", default="qr-art.png")
    args = ap.parse_args()

    out = Path(args.out).expanduser()
    crudo = out.with_name(f"{out.stem}_arte{out.suffix}")

    print(f"generando ({args.scale} de control, {args.steps} pasos)…", flush=True)
    art = generar(args.url, args.prompt, args.scale, args.steps, args.seed)
    art.save(crudo)
    print("arte crudo →", crudo, "| lee:", leer(crudo) == args.url)

    final, alfa = reforzar(art, args.url, out)
    if not final:
        print("NINGÚN refuerzo decodifica: baja la escena a formas más grandes o sube la escala")
        return 1

    Image.open(final).convert("RGB").resize((1024, 1024), Image.LANCZOS).save(out)
    final.unlink(missing_ok=True)
    ok = leer(out) == args.url
    print(f"entregable → {out} | alfa {alfa} | verificado a 1024 px: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
