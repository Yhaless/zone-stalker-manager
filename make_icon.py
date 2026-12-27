"""
Gera 3 variações de ícone temático para o Zone Stalker Gerenciador.
Rode:  python make_icon.py
Saída: icon_radiation.ico, icon_gasmask.ico, icon_zs.ico
       (e um .png de cada um para preview)
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
OUT = Path(__file__).parent

# Paleta
BG_DARK    = (28, 40, 22, 255)      # verde militar escuro
BG_RING    = (90, 130, 60, 255)     # verde olive
YELLOW     = (255, 210, 30, 255)    # amarelo hazard
MASK_COLOR = (75, 85, 65, 255)      # cinza-esverdeado (máscara)
LENS_DARK  = (50, 60, 50, 255)
LENS_GLOW  = (140, 200, 140, 255)
LENS_HIGH  = (220, 255, 220, 255)
FILTER     = (50, 55, 45, 255)
BLACK      = (20, 20, 20, 255)


def _bg(draw, size):
    """Fundo circular com anel."""
    draw.ellipse([2, 2, size - 2, size - 2], fill=BG_DARK)
    draw.ellipse([6, 6, size - 6, size - 6], outline=BG_RING, width=5)


def _save(img, path_ico):
    img.save(path_ico, format="ICO", sizes=SIZES)
    img.save(str(path_ico).replace(".ico", ".png"))
    print(f"  ✅ {path_ico.name}")


# Opção 1 — Trefoil de radiação (clássico "Zona")
def make_radiation(path_ico: Path):
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _bg(d, size)

    cx = cy = size // 2

    # Ponto central
    r_c = 22
    d.ellipse([cx - r_c, cy - r_c, cx + r_c, cy + r_c], fill=YELLOW)

    # 3 pás (60° cada) com 60° de intervalo entre elas
    r_out, r_in = 105, 42
    for center_angle in (270, 30, 150):  # topo, baixo-direita, baixo-esquerda
        start, end = center_angle - 30, center_angle + 30
        pts = []
        for a in range(start, end + 1, 2):
            rad = math.radians(a)
            pts.append((cx + r_out * math.cos(rad), cy + r_out * math.sin(rad)))
        for a in range(end, start - 1, -2):
            rad = math.radians(a)
            pts.append((cx + r_in * math.cos(rad), cy + r_in * math.sin(rad)))
        d.polygon(pts, fill=YELLOW)

    _save(img, path_ico)


# Opção 2 — Máscara de gás (silhueta)
def make_gasmask(path_ico: Path):
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _bg(d, size)

    cx, cy = size // 2, size // 2

    # Corpo da máscara
    d.ellipse([cx - 75, cy - 95, cx + 75, cy + 55], fill=MASK_COLOR)
    # Testa (mais escura)
    d.ellipse([cx - 75, cy - 95, cx + 75, cy - 40], fill=(60, 70, 52, 255))

    # Lente esquerda
    d.ellipse([cx - 55, cy - 40, cx - 15, cy - 5],
              fill=LENS_DARK, outline=BLACK, width=3)
    d.ellipse([cx - 48, cy - 35, cx - 22, cy - 12], fill=LENS_GLOW)
    d.ellipse([cx - 44, cy - 30, cx - 32, cy - 18], fill=LENS_HIGH)

    # Lente direita
    d.ellipse([cx + 15, cy - 40, cx + 55, cy - 5],
              fill=LENS_DARK, outline=BLACK, width=3)
    d.ellipse([cx + 22, cy - 35, cx + 48, cy - 12], fill=LENS_GLOW)
    d.ellipse([cx + 32, cy - 30, cx + 44, cy - 18], fill=LENS_HIGH)

    # Filtro (canister inferior)
    d.ellipse([cx - 28, cy + 30, cx + 28, cy + 80],
              fill=FILTER, outline=BLACK, width=3)
    # Grade do filtro
    for y in range(cy + 42, cy + 75, 6):
        d.line([(cx - 20, y), (cx + 20, y)], fill=BLACK, width=2)

    _save(img, path_ico)


# Opção 3 — Monograma "ZS" com anel hazard
def make_zs(path_ico: Path):
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _bg(d, size)

    # Anel amarelo espesso
    d.ellipse([16, 16, size - 16, size - 16], outline=YELLOW, width=10)

    # Texto "ZS"
    try:
        font = ImageFont.truetype("arialbd.ttf", 120)
    except OSError:
        font = ImageFont.load_default()

    text = "ZS"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1]
    d.text((tx, ty), text, fill=YELLOW, font=font)

    _save(img, path_ico)


def main():
    print("Gerando ícones...")
    make_radiation(OUT / "icon_radiation.ico")
    make_gasmask(OUT / "icon_gasmask.ico")
    make_zs(OUT / "icon_zs.ico")
    print("\nProntos! Abra os .png para visualizar:")
    print("  • icon_radiation.png   (radiação — clássico 'Zona')")
    print("  • icon_gasmask.png     (máscara de gás)")
    print("  • icon_zs.png          (monograma ZS)")
    print("\nEscolha o que mais gostar e renomeie para 'icon.ico'.")


if __name__ == "__main__":
    main()
