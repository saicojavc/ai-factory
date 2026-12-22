# QR Monster: receta de difusión en local

ControlNet *QR Monster* dibuja una escena y mete el código dentro. No es un QR
decorado: el patrón sale de la imagen de control y el modelo lo reinterpreta.

## Pipeline mínimo

```python
import torch
from diffusers import StableDiffusionControlNetPipeline, ControlNetModel, UniPCMultistepScheduler

cn = ControlNetModel.from_pretrained(
    "monster-labs/control_v1p_sd15_qrcode_monster", torch_dtype=torch.float32)
pipe = StableDiffusionControlNetPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5", controlnet=cn,
    safety_checker=None, torch_dtype=torch.float32)
pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)

img = pipe(prompt=..., negative_prompt="blurry, readable words, letters, watermark, low contrast",
           image=control, num_inference_steps=26, guidance_scale=7.0,
           controlnet_conditioning_scale=1.85, generator=torch.Generator("cpu").manual_seed(21)).images[0]
```

Instalación en CPU: `pip install torch --index-url https://download.pytorch.org/whl/cpu`
(~200 MB) y `diffusers transformers accelerate safetensors`. Modelos: ~5 GB entre base
(v1.5 fp32) y controlnet. Sin GPU, 512×512 a 26 pasos tarda **4-5 min por imagen** en 12
núcleos; con GPU, segundos.

## Qué prompts funcionan

Funcionó: *«flat vector illustration of a developer workstation seen from above: laptop
with colourful code on screen, mechanical keyboard, coffee mug, small green android robot
figure, terracotta and cream palette, clean shapes, soft shadow»* → se reconoce el androide
y el teclado, y con refuerzo al 38 % el código lee.

Falló: *«close-up poster of a code editor window filled with lines of colourful code»* →
marasmo de barras; el texto y las tramas finas compiten con los módulos y no queda ni arte
ni código.

Regla práctica: **pocos objetos, formas grandes, vista cenital o isométrica**. La paleta se
pide pero SD1.5 la ignora a menudo (salió rosa/verde cuando se pidió teja y crema); si hace
falta la paleta, se corrige después con una curva de color suave y **se vuelve a verificar**.

## Refuerzo de módulos (lo que hace que escanee sin matar el arte)

1. Reconstruir la matriz real: `segno.make(url, error="h")`, margen 4, escalada al tamaño
de la imagen (celda = ancho / (módulos + 8)).
2. Máscara en escala de grises: 0 donde hay módulo negro, 255 en el resto; desenfoque
Gaussiano de ~0.10 celda para que el borde no parezca pegado.
3. Mezcla: `salida = arte·(1-α) + máscara·α`, con α ascendente.
4. Quedarse con el **primer α que decodifica** (con zxing), no con el más alto.

Valores medidos sobre arte generado a 1.85: α 0.30 no lee, **0.38 lee**, 0.46 y 0.55 leen
pero ya aplanan el dibujo. Sobre arte a 1.9-2.0 el umbral sube a ~0.45. Sobre el arte puro
(α 0) casi nunca lee: no se pierde tiempo probándolo como entrega final.

## Lectores: orden de confianza

`zxing-cpp` > `cv2.QRCodeDetector`. Casos reales: imágenes que cv2 daba por muertas y
zxing leía sin problema. Se verifica siempre comparando el texto decodificado con la URL
exacta (`==`), no solo «hay resultado».

## Entrega

- PNG a 1024 px (upscale LANCZOS) y re-verificar tras el escalado: es una operación
  barata y el redimensionado puede romper el último intento.
- Nombrar el archivo por su uso (`qr-dev-artistico.png`), no por la técnica.
- Si se entregan dos variantes (con y sin corrección de color), decir cuál está verificada.
