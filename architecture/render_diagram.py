from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1600, 1000
BACKGROUND = "#101827"
PANEL = "#19263a"
PANEL_ALT = "#1e3047"
TEXT = "#f4f7fb"
MUTED = "#a9b8cb"
CYAN = "#62d6d0"
YELLOW = "#f3ca69"
PURPLE = "#b9a3ff"
GREEN = "#7ee0aa"


def font(size, bold=False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def center_text(draw, box, title, detail, accent):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=18, fill=PANEL, outline=accent, width=3)
    title_font = font(27, True)
    detail_font = font(19)
    title_box = draw.textbbox((0, 0), title, font=title_font)
    draw.text(((x1 + x2 - (title_box[2] - title_box[0])) / 2, y1 + 21), title, font=title_font, fill=TEXT)
    lines = detail.split("\n")
    total_height = len(lines) * 29
    start_y = y1 + 59 + max(0, ((y2 - y1) - 74 - total_height) / 2)
    for index, line in enumerate(lines):
        bounds = draw.textbbox((0, 0), line, font=detail_font)
        draw.text(((x1 + x2 - (bounds[2] - bounds[0])) / 2, start_y + index * 29), line, font=detail_font, fill=MUTED)


def arrow(draw, start, end, color=CYAN):
    draw.line([start, end], fill=color, width=4)
    x1, y1 = start
    x2, y2 = end
    if abs(x2 - x1) > abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        head = [(x2, y2), (x2 - 13 * direction, y2 - 8), (x2 - 13 * direction, y2 + 8)]
    else:
        direction = 1 if y2 > y1 else -1
        head = [(x2, y2), (x2 - 8, y2 - 13 * direction), (x2 + 8, y2 - 13 * direction)]
    draw.polygon(head, fill=color)


image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
draw = ImageDraw.Draw(image)

draw.text((76, 43), "SIWES PRO", font=font(22, True), fill=CYAN)
draw.text((76, 77), "Verification workflow architecture", font=font(40, True), fill=TEXT)
draw.text((76, 131), "Sanitized view generated from the supplied 82-node n8n export", font=font(20), fill=MUTED)

center_text(draw, (510, 190, 1090, 290), "Mobile application", "React Native and Expo client", CYAN)
arrow(draw, (800, 291), (800, 340))
center_text(
    draw,
    (270, 345, 1330, 485),
    "n8n webhook layer",
    "/attendance-check   /send-otp   /verify-otp\n/vision-check   /send-reference-letter",
    YELLOW,
)
arrow(draw, (800, 486), (800, 535), YELLOW)
center_text(
    draw,
    (270, 540, 1330, 700),
    "Server-side verification and routing",
    "Token validation   |   placement and duplicate checks\nGeofence and vision branches   |   OTP limits and reference requests",
    PURPLE,
)

service_boxes = [
    ((55, 810, 410, 940), "Firebase Firestore", "Placements, OTP, passes,\nand attendance records", GREEN),
    ((445, 810, 800, 940), "Google identity", "ID token validation\nand geocoding", CYAN),
    ((845, 810, 1200, 940), "OpenAI vision", "Configured model checks\nfor submitted images", PURPLE),
    ((1235, 810, 1545, 940), "Gmail", "OTP and notification\ndelivery", YELLOW),
]
for box, title, detail, accent in service_boxes:
    center_text(draw, box, title, detail, accent)

origins = [410, 670, 930, 1190]
for origin, (box, _, _, accent) in zip(origins, service_boxes):
    x1, y1, x2, _ = box
    target_x = (x1 + x2) // 2
    draw.line([(origin, 700), (origin, 755), (target_x, 755)], fill=accent, width=3)
    arrow(draw, (target_x, 755), (target_x, 805), accent)

footer = "Architecture summary only. This image is not a live n8n editor screenshot."
draw.text((76, 965), footer, font=font(16), fill=MUTED)

image.save(ROOT / "workflow-diagram.png", optimize=True)
