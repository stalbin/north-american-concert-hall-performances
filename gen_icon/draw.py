"""Förenklad teckning av en konsertmussla (eget, generiskt motiv, ingen särskild scen eller logotyp): fyra
koncentriska valv över en scen, och publikens rader som svaga bågar framför. Bara fyllda former, så att den syns
även i små storlekar. Genererar SVG (för Play-grafik) och Android VectorDrawable (appikon)."""
P = "#1E3557"   # mörkt marinblå
S = []          # (pathdata, mode) mode: "fill" eller ("stroke", bredd)


def rect(x, y, w, h, mode="fill"):
    S.append((f"M{x:.2f},{y:.2f}h{w:.2f}v{h:.2f}h{-w:.2f}z", mode))


def half_ring(cx, cy, r_out, r_in):
    """Övre halvan av en ring: ett valv."""
    S.append((f"M{cx - r_out:.2f},{cy:.2f}A{r_out:.2f},{r_out:.2f} 0 0,1 {cx + r_out:.2f},{cy:.2f}"
              f"L{cx + r_in:.2f},{cy:.2f}A{r_in:.2f},{r_in:.2f} 0 0,0 {cx - r_in:.2f},{cy:.2f}z", "fill"))


def row(x0, x1, y, sag, t):
    """En publikrad: ett tunt band som böjer sig nedåt mot mitten."""
    m = (x0 + x1) / 2
    S.append((f"M{x0:.2f},{y:.2f}Q{m:.2f},{y + sag:.2f} {x1:.2f},{y:.2f}"
              f"L{x1:.2f},{y + t:.2f}Q{m:.2f},{y + sag + t:.2f} {x0:.2f},{y + t:.2f}z", "fill"))


CX, CY = 50.0, 58.0
# --- valven: tjockast ytterst, tunnare inåt
for r_out, r_in in ((40.0, 34.5), (30.5, 26.5), (22.5, 19.5), (15.5, 13.3)):
    half_ring(CX, CY, r_out, r_in)
# --- scenen
rect(6.0, CY, 88.0, 3.6)
rect(12.0, CY + 3.6, 76.0, 1.6)
# --- publikens rader framför scenen
row(14.0, 86.0, 69.0, 5.0, 2.2)
row(8.0, 92.0, 76.5, 6.5, 2.2)

BOUNDS = (6, 18, 94, 85.5)  # x0,y0,x1,y1


def svg(size, bg="#FFFFFF", pad=0.12, extra=""):
    x0, y0, x1, y1 = BOUNDS
    w, h = x1 - x0, y1 - y0
    s = size * (1 - 2 * pad) / max(w, h)
    tx = (size - w * s) / 2 - x0 * s
    ty = (size - h * s) / 2 - y0 * s
    body = []
    for d, mode in S:
        if mode == "fill":
            body.append(f'<path d="{d}" fill="{P}"/>')
        else:
            body.append(f'<path d="{d}" fill="none" stroke="{P}" stroke-width="{mode[1]}" stroke-linejoin="round" stroke-linecap="round"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<rect width="{size}" height="{size}" fill="{bg}"/>'
            f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})">{"".join(body)}</g>{extra}</svg>')


def drawing_group(_):
    out = []
    for d, mode in S:
        if mode == "fill":
            out.append(f'        <path android:fillColor="{P}" android:pathData="{d}" />')
        else:
            out.append(f'        <path android:strokeColor="{P}" android:strokeWidth="{mode[1]}" android:strokeLineJoin="round" '
                       f'android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="{d}" />')
    return "\n".join(out)


def vector(scale):
    x0, y0, x1, y1 = BOUNDS
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = 54 - cx * scale, 54 - cy * scale
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<!-- Förenklad teckning av en konsertmussla (generiskt motiv). 108×108 dp med säker zon i mitten. -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            f'    <group android:translateX="{tx:.2f}" android:translateY="{ty:.2f}" android:scaleX="{scale}" android:scaleY="{scale}">\n'
            + drawing_group(None) + '\n    </group>\n</vector>\n')


if __name__ == "__main__":
    # Kör från gen_icon/: skriver icon.svg och ic_launcher_foreground.xml (kopiera till android/app/src/main/res/drawable/)
    open("icon.svg", "w").write(svg(512, pad=0.10))
    open("ic_launcher_foreground.xml", "w").write(vector(0.62))
    print(len(S), "former")
