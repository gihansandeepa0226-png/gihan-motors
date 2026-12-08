import io
import random
import base64
import hashlib
import hmac
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont


def _answer_digest(answer):
    normalized_answer = str(answer).strip().lower().encode('utf-8')
    secret_key = settings.SECRET_KEY.encode('utf-8')
    return hmac.new(secret_key, normalized_answer, hashlib.sha256).hexdigest()


def generate_captcha(challenge_type='math'):
    """
    Generates a visual CAPTCHA image and returns (image_base64_data_url, answer).
    Supports either simple arithmetic math challenge or alphanumeric codes.
    """
    width = 180
    height = 54

    # Background color - sophisticated soft cream/slate tone
    bg_color = (245, 247, 245)
    image = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(image)

    if challenge_type == 'math':
        num1 = random.randint(3, 19)
        num2 = random.randint(2, 12)
        operation = random.choice(['+', '-'])
        if operation == '+':
            answer = str(num1 + num2)
            display_text = f"{num1} + {num2} = ?"
        else:
            # Ensure positive answer
            if num1 < num2:
                num1, num2 = num2, num1
            answer = str(num1 - num2)
            display_text = f"{num1} - {num2} = ?"
    else:
        # Alphanumeric text (excluding confusing characters 0, O, 1, I, l)
        chars = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ'
        answer = ''.join(random.choice(chars) for _ in range(5))
        display_text = ' '.join(list(answer))

    # Add random background noise lines
    line_colors = [
        (180, 195, 185),
        (205, 180, 130),
        (160, 175, 165),
        (215, 200, 170)
    ]
    for _ in range(7):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)], fill=random.choice(line_colors), width=random.randint(1, 2))

    # Add random background noise dots
    for _ in range(120):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=(random.randint(140, 200), random.randint(140, 200), random.randint(140, 200)))

    # Draw characters with varying positions and colors
    char_colors = [
        (11, 43, 32),    # Deep British Racing Green
        (197, 155, 60),  # Heritage Gold
        (25, 35, 30),    # Slate Charcoal
        (130, 95, 30),   # Bronze
    ]

    # Use default font or truetype if available
    try:
        # Try loading standard windows font
        font = ImageFont.truetype("arial.ttf", 26)
    except Exception:
        font = ImageFont.load_default()

    # Draw the text centered
    bbox = draw.textbbox((0, 0), display_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    start_x = (width - text_width) // 2
    start_y = (height - text_height) // 2

    # Draw with subtle drop shadow for depth
    draw.text((start_x + 1, start_y + 1), display_text, fill=(210, 210, 205), font=font)
    draw.text((start_x, start_y), display_text, fill=random.choice(char_colors), font=font)

    # Encode to base64 PNG data-uri
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    img_bytes = buffer.getvalue()
    b64_str = base64.b64encode(img_bytes).decode('utf-8')
    data_uri = f"data:image/png;base64,{b64_str}"

    return data_uri, answer


def set_session_captcha(request, challenge_type='math'):
    """Generates a new captcha and stores its hash in the session."""
    data_uri, answer = generate_captcha(challenge_type)
    request.session['captcha_answer_hash'] = _answer_digest(answer)
    request.session['captcha_image'] = data_uri
    request.session.modified = True
    return data_uri


def verify_session_captcha(request, user_input):
    """Verifies and consumes the session's one-time CAPTCHA challenge."""
    stored_hash = request.session.pop('captcha_answer_hash', None)
    if not user_input or not stored_hash:
        return False
    return hmac.compare_digest(_answer_digest(user_input), stored_hash)

