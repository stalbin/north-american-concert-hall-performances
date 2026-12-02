"""Förenklad linjeteckning av Salle Le Peletier (Paris Opéra 1821–1873), egen teckning.
Genererar SVG (för Play-grafik) och Android VectorDrawable (appikon)."""
P = "#FFFFFF"   # vit teckning (North American: European-ikonen inverterad, vitt hus på lila botten)
BG = "#3B1F4E"  # mörklila bakgrund
S = []          # (pathdata, mode) mode: "fill" eller ("stroke", bredd)

def rect(x, y, w, h, mode="fill"):
    S.append((f"M{x:.2f},{y:.2f}h{w:.2f}v{h:.2f}h{-w:.2f}z", mode))

def arch(x, y, w, h, mode="fill"):
    """Rundbågigt fönster: (x,y)=övre vänstra hörnet av bågens ruta."""
    r = w / 2
    S.append((f"M{x:.2f},{y+h:.2f}V{y+r:.2f}A{r:.2f},{r:.2f} 0 0 1 {x+w:.2f},{y+r:.2f}V{y+h:.2f}z", mode))

def line(d, w=1.0):
    S.append((d, ("stroke", w)))

def statue(cx, base):
    # liten stående figur på balustraden
    S.append((f"M{cx-1.2:.2f},{base:.2f}h2.4v-0.6h-0.5l-0.2,-3.4h-1.0l-0.2,3.4h-0.5z", "fill"))  # sockel + kropp
    S.append((f"M{cx:.2f},{base-5.0:.2f}m-0.85,0a0.85,0.85 0 1 0 1.7,0a0.85,0.85 0 1 0 -1.7,0", "fill"))  # huvud

# --- tak (låg sadel bakom balustraden)
line("M27,30 L50,21.5 L73,30", 1.0)
# --- balustrad med statyer
rect(22, 30, 56, 1.4)
for i in range(8):
    statue(25.5 + i * 7.0, 30)
# --- huvudlist
rect(21, 32.2, 58, 2.2)
# --- övervåning: 7 bågfönster mellan parkolonner
for i in range(7):
    x = 24.6 + i * 7.4
    arch(x + 1.5, 37.5, 4.0, 12.5)
for i in range(8):
    x = 24.6 + i * 7.4
    line(f"M{x-0.6:.2f},35 V52", 0.7)
    line(f"M{x+0.6:.2f},35 V52", 0.7)
rect(23, 52, 54, 0.9)        # bröstning/list under fönstren
rect(21.5, 53.6, 57, 1.8)    # mellanlist
# --- markis (glastak över entrén)
S.append(("M24,56.2 L76,56.2 L78,59.6 L22,59.6 z", "fill"))
# --- arkad i bottenvåningen: 7 bågar
for i in range(7):
    x = 24.6 + i * 7.4
    arch(x + 1.0, 61.5, 5.0, 12.0)
# --- flyglar
for x0 in (13.5, 78.5):
    line(f"M{x0},38 H{x0+8} V75 H{x0} Z", 1.0)
    rect(x0 - 0.5, 36.4, 9, 1.6)
    arch(x0 + 2.2, 41.5, 3.6, 9.5)
    arch(x0 + 2.0, 62, 4.0, 11)
    line(f"M{x0},55 H{x0+8}", 0.7)
# --- huvudbyggnadens kontur
line("M22,34.4 V75 M78,34.4 V75", 1.0)
# --- sockel och trappsteg
rect(12, 75, 76, 1.8)
rect(10, 77.6, 80, 1.4)

BOUNDS = (10, 20, 90, 79)  # x0,y0,x1,y1

def svg(size, bg=BG, pad=0.12, extra=""):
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

def drawing_group(transform_attrs):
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
            '<!-- Förenklad linjeteckning av Salle Le Peletier, Paris Opéra 1821–1873. 108×108 dp med säker zon i mitten. -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            f'    <group android:translateX="{tx:.2f}" android:translateY="{ty:.2f}" android:scaleX="{scale}" android:scaleY="{scale}">\n'
            + drawing_group(None) + '\n    </group>\n</vector>\n')

if __name__ == "__main__":
    import sys
    open("icon.svg", "w").write(svg(512, pad=0.10))
    open("ic_launcher_foreground.xml", "w").write(vector(0.7))
    print(len(S), "former")
