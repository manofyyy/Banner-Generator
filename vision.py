from PIL import Image, ImageDraw, ImageFont
import io
import base64


def _load_font(font_size=48):
    for candidate in ('arial.ttf', r'C:\Windows\Fonts\arial.ttf'):
        try:
            return ImageFont.truetype(candidate, font_size)
        except OSError:
            continue
    return ImageFont.load_default()


def generate_banner(image_path, text, font_size=48, text_color='#ffffff'):
    with Image.open(image_path) as opened:
        image = opened.convert('RGBA')

    if text:
        draw = ImageDraw.Draw(image)
        font = _load_font(font_size)
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
        except ValueError:
            text_width, text_height = draw.textsize(text, font=font)
            bbox = (0, 0, text_width, text_height)

        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (image.width - text_width) // 2 - bbox[0]
        y = (image.height - text_height) // 2 - bbox[1]
        draw.text((x, y), text, fill=text_color, font=font)

    buf = io.BytesIO()
    image.save(buf, format='PNG')
    buf.seek(0)

    return base64.b64encode(buf.read()).decode('utf-8')
