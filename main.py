"""
One Image: Dog Pretending It Never Touched the Sofa Cushion

Three original concepts drafted:
1. MUGSHOT INNOCENT: A golden retriever sits bolt-upright in the exact
   centre of a blizzard of white cushion fluff, chin high, eyes slid
   sideways, one tuft stuck on its nose and another on its ear, torn
   teal cushion gaping open directly behind it like evidence.
2. HALO ALIBI: The dog wears a crooked halo made of fluff, paws neatly
   together, while feathers/fluff still rain down around a shredded sofa.
3. EMPTY SEAT: The dog sits politely on the floor beside the sofa,
   staring at the camera, with a dog-shaped hollow in the exploded
   cushion and a fluff trail leading straight to its paws.

Chosen: Concept 1 (with a hint of 2's fluff-on-head). It reads at
thumbnail size: big golden dog + white fluff everywhere + torn cushion
behind + sideways innocent eyes = the joke in one glance.

Stdlib-only deterministic drawing: scanline shape primitives on a
supersampled buffer, box downsample, PNG via struct + zlib.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output, fallback ./entry.png).
"""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)

def px(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i+1], buf[i+2] = c

def blend(x, y, c, a):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i]   = int(buf[i]   * (1-a) + c[0] * a)
        buf[i+1] = int(buf[i+1] * (1-a) + c[1] * a)
        buf[i+2] = int(buf[i+2] * (1-a) + c[2] * a)

# --- scanline primitives (coords in final-image space, scaled by S) ---
def rect(x0, y0, x1, y1, c):
    for y in range(int(y0*S), int(y1*S)):
        base = y * SW * 3
        for x in range(int(x0*S), int(x1*S)):
            i = base + x*3
            buf[i], buf[i+1], buf[i+2] = c

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy-R)*S), int((cy+R)*S)+1):
        for x in range(int((cx-R)*S), int((cx+R)*S)+1):
            dx, dy = x/S - cx, y/S - cy
            u = (dx*ca + dy*sa) / rx
            v = (-dx*sa + dy*ca) / ry
            if u*u + v*v <= 1.0:
                px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)*S), int(max(ys)*S)+1):
        fy = y / S
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                xs.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            for x in range(int(xs[i]*S), int(xs[i+1]*S)+1):
                px(x, y, c)

def line(x1, y1, x2, y2, w, c):
    steps = int(max(abs(x2-x1), abs(y2-y1)) * S) + 1
    for i in range(steps+1):
        t = i / steps
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, w/2, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)]:
        circle(cx, cy, r, c)

def fluff(cx, cy, r, c=(250, 248, 240), shade=(222, 216, 200)):
    """A cloud-like tuft: overlapping circles, shaded base, bright top."""
    for dx, dy, rr in [(-0.55,0.15,0.55),(0.55,0.15,0.55),(0,0.3,0.62),
                       (-0.3,-0.15,0.5),(0.3,-0.15,0.5),(0,-0.35,0.48)]:
        circle(cx+dx*r, cy+dy*r, rr*r, shade)
    for dx, dy, rr in [(-0.55,0.02,0.5),(0.55,0.02,0.5),(0,0.12,0.58),
                       (-0.3,-0.28,0.46),(0.3,-0.28,0.46),(0,-0.48,0.44)]:
        circle(cx+dx*r, cy+dy*r, rr*r, c)

# palette
WALL   = (246, 224, 190)
WALL_D = (238, 210, 168)
FLOOR  = (176, 122, 80)
FLOOR_D= (156, 104, 64)
TEAL   = (38, 128, 134)
TEAL_D = (28, 102, 108)
TEAL_L = (58, 152, 156)
GOLD   = (232, 168, 76)
GOLD_D = (205, 138, 52)
GOLD_L = (246, 196, 110)
CREAM  = (252, 236, 205)
DARK   = (52, 36, 28)
PINK   = (238, 140, 150)

def draw():
    # room: wall + floor + skirting
    rect(0, 0, W, 760, WALL)
    for i in range(6):  # subtle wall panels
        rect(40 + i*170, 60, 46 + i*170, 700, WALL_D)
    rect(0, 740, W, 762, WALL_D)
    rect(0, 762, W, H, FLOOR)
    for i in range(5):
        rect(0, 800 + i*52, W, 804 + i*52, FLOOR_D)
    # picture frame, slightly crooked (collateral damage)
    poly([(96,120),(268,104),(282,252),(110,268)], (120,84,52))
    poly([(116,138),(252,126),(262,236),(126,250)], (198,226,232))
    circle(190, 178, 34, (250,214,110))          # sun in picture
    poly([(126,250),(190,196),(262,236),(262,250)], (120,180,120))
    # rug
    ellipse(512, 918, 430, 96, (186, 84, 76))
    ellipse(512, 918, 380, 78, (204, 104, 92))
    ellipse(512, 918, 300, 56, (220, 130, 112))

    # ---- sofa ----
    # shadow
    for y in range(830*S, 900*S):
        for x in range(80*S, 944*S):
            dx, dy = (x/S-512)/440, (y/S-872)/46
            if dx*dx + dy*dy <= 1:
                blend(x, y, (90, 50, 30), 0.35)
    rrect(96, 330, 928, 640, 60, TEAL_D)          # back
    rrect(120, 354, 904, 616, 48, TEAL)
    # back cushions (left/right intact)
    rrect(150, 380, 380, 600, 36, TEAL_L)
    rrect(644, 380, 874, 600, 36, TEAL_L)
    for cx in (265, 759):                          # buttons
        circle(cx, 490, 12, TEAL_D)
    # centre cushion: EXPLODED — dark torn cavity with jagged fabric flaps
    rrect(396, 380, 628, 600, 36, TEAL_L)
    poly([(430,420),(500,396),(560,430),(600,470),(580,540),(610,580),
          (520,596),(450,580),(420,520),(446,470)], (24, 58, 62))
    # jagged teal flaps peeling outward
    poly([(430,420),(396,380),(470,392),(500,396)], TEAL_D)
    poly([(600,470),(644,440),(628,540),(580,540)], TEAL_D)
    poly([(450,580),(420,628),(540,610),(520,596)], TEAL_D)
    poly([(560,430),(628,396),(612,470),(600,470)], TEAL)
    # fluff bursting out of the cavity
    fluff(512, 470, 92)
    fluff(452, 540, 64); fluff(578, 536, 66)
    fluff(512, 396, 54)
    # seat base + arms
    rrect(110, 596, 914, 762, 30, TEAL)
    rrect(70, 470, 190, 760, 48, TEAL_D)           # left arm
    rrect(834, 470, 954, 760, 48, TEAL_D)          # right arm
    rrect(88, 488, 172, 620, 36, TEAL)
    rrect(852, 488, 936, 620, 36, TEAL)
    rect(150, 760, 190, 830, (90,60,40)); rect(834, 760, 874, 830, (90,60,40))

    # ---- fluff everywhere: seat, arms, air, floor ----
    for cx, cy, r in [(240,620,52),(330,648,44),(700,630,50),(790,656,42),
                      (130,470,40),(900,462,44),(210,540,34),(820,548,36)]:
        fluff(cx, cy, r)
    # airborne tufts (still settling)
    for cx, cy, r in [(180,300,30),(330,240,24),(690,226,28),(850,310,26),
                      (440,180,20),(600,160,22),(120,420,22),(916,410,20),
                      (262,150,18),(770,140,18)]:
        fluff(cx, cy, r)
    # floor piles
    for cx, cy, r in [(170,880,74),(300,930,60),(760,920,66),(880,862,58),
                      (120,790,44),(910,780,42),(420,962,52),(640,966,54)]:
        fluff(cx, cy, r)

    # exploded centre cushion framing the dog: big jagged torn hole whose
    # dark edges and peeling flaps stay visible around head and shoulders
    poly([(300,430),(400,340),(512,378),(624,340),(724,430),(682,530),
          (724,624),(560,652),(452,652),(300,624),(342,530)], (22,54,58))
    poly([(352,420),(330,340),(430,356),(420,352)], TEAL_D)   # top-left flap
    poly([(672,420),(696,338),(596,356),(604,352)], TEAL_D)   # top-right flap
    poly([(348,612),(318,676),(452,648),(452,640)], TEAL)     # bottom-left flap
    poly([(676,612),(708,676),(572,648),(560,640)], TEAL)     # bottom-right flap
    for cx, cy, r in [(322,462,40),(702,462,40),(512,362,46),
                      (352,606,38),(672,606,38)]:
        fluff(cx, cy, r)
    # stuffing strands trailing from the tear
    for x1, y1, x2, y2 in [(380,420,330,470),(644,420,694,470),
                           (512,380,512,330),(400,600,350,640),(624,600,674,640)]:
        line(x1, y1, x2, y2, 7, (250,248,240))

    # ---- the dog, sitting proudly in the middle of it all ----
    # tail sweeping the fluff (guilty tail, still wagging)
    ellipse(742, 884, 118, 34, GOLD_D, rot=-0.35)
    ellipse(742, 878, 104, 26, GOLD, rot=-0.35)
    # haunches / sitting body
    ellipse(392, 836, 96, 92, GOLD_D)              # left haunch
    ellipse(632, 836, 96, 92, GOLD_D)              # right haunch
    ellipse(512, 730, 150, 196, GOLD)              # torso
    ellipse(512, 772, 104, 150, GOLD_L)            # chest light
    ellipse(512, 800, 76, 112, CREAM)              # cream chest bib
    # front legs straight down, paws neatly together (very innocent)
    rrect(440, 760, 500, 946, 28, GOLD)
    rrect(524, 760, 584, 946, 28, GOLD)
    ellipse(468, 952, 46, 24, GOLD_L)              # paws
    ellipse(556, 952, 46, 24, GOLD_L)
    for px_ in (448, 468, 488, 536, 556, 576):     # toe lines
        line(px_, 938, px_, 958, 5, GOLD_D)
    # hind paws poking out sideways
    ellipse(356, 934, 62, 28, GOLD_L, rot=0.25)
    ellipse(668, 934, 62, 28, GOLD_L, rot=-0.25)

    # head, chin high
    ellipse(512, 452, 138, 128, GOLD)              # skull
    ellipse(512, 486, 112, 96, GOLD_L)
    # floppy ears
    ellipse(392, 470, 52, 118, GOLD_D, rot=0.28)
    ellipse(632, 470, 52, 118, GOLD_D, rot=-0.28)
    ellipse(398, 486, 34, 92, (186,118,42), rot=0.28)
    ellipse(626, 486, 34, 92, (186,118,42), rot=-0.28)
    # muzzle
    ellipse(512, 540, 78, 58, CREAM)
    ellipse(512, 508, 40, 30, (70,48,40))          # nose
    ellipse(498, 498, 13, 9, (140,110,96))         # nose shine
    line(512, 534, 512, 556, 6, DARK)              # mouth stem
    # tight, flat, "I know nothing" mouth
    line(512, 556, 478, 566, 7, DARK)
    line(512, 556, 546, 566, 7, DARK)
    # eyes slid hard sideways (classic guilty-innocent look)
    for cx in (452, 572):
        ellipse(cx, 452, 30, 34, (255,255,255))
        circle(cx-14, 446, 15, DARK)               # pupils far left/up
        circle(cx-19, 440, 5, (255,255,255))
    # raised innocent brows
    line(424, 404, 478, 392, 11, GOLD_D)
    line(546, 392, 600, 404, 11, GOLD_D)
    # blush of innocence
    ellipse(420, 522, 26, 15, PINK)
    ellipse(604, 522, 26, 15, PINK)
    # evidence: tuft on nose, tuft on ear, tuft on head like a halo scrap
    fluff(548, 492, 26)
    fluff(384, 386, 34)
    fluff(512, 322, 40)
    fluff(648, 560, 30)
    # a few last drifting specks
    for cx, cy in [(300,360),(720,370),(380,270),(650,290),(512,120),
                   (220,640),(810,660),(160,700),(870,720)]:
        fluff(cx, cy, 14)

def downsample():
    out = bytearray(W * H * 3)
    n = S * S
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y*S+dy) * SW + x*S) * 3
                for dx in range(S):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            o = (y * W + x) * 3
            out[o], out[o+1], out[o+2] = r//n, g//n, b//n
    return bytes(out)

def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y*W*3:(y+1)*W*3] for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    draw()
    rgb = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path, rgb)
    except OSError:
        path = "entry.png"
        size = write_png(path, rgb)
    print(f"wrote {path} ({W}x{H}, {size} bytes)")

if __name__ == "__main__":
    main()
