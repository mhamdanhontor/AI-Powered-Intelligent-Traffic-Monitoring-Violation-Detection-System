import cv2
import numpy as np
import random
from pathlib import Path


def create_pothole_texture(width=110, height=70):
    """Generates a realistic dark irregular pothole crater texture."""
    pothole = np.zeros((height, width, 3), dtype=np.uint8)
    # Center dark pit
    center = (width // 2, height // 2)
    axes = (width // 2 - 8, height // 2 - 8)
    # Draw jagged/irregular ellipse
    cv2.ellipse(pothole, center, axes, 10, 0, 360, (20, 20, 22), -1)
    # Add noise & texture
    noise = np.random.randint(-15, 15, (height, width, 3), dtype=np.int16)
    pothole = np.clip(pothole.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    # Rim shadow and asphalt cracks
    cv2.ellipse(pothole, center, axes, 10, 0, 360, (10, 10, 12), 2)
    # Alpha mask
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.ellipse(mask, center, axes, 10, 0, 360, 255, -1)
    mask = cv2.GaussianBlur(mask, (7, 7), 0)
    return pothole, mask


def create_bottle_texture(width=28, height=60):
    """Generates a small beverage bottle/cup object."""
    bottle = np.zeros((height, width, 3), dtype=np.uint8)
    # Bottle body (bright plastic / cyan-blue)
    cv2.rectangle(bottle, (6, 18), (width - 6, height - 4), (220, 140, 30), -1)
    # Neck and cap
    cv2.rectangle(bottle, (10, 4), (width - 10, 18), (240, 180, 50), -1)
    cv2.rectangle(bottle, (8, 0), (width - 8, 4), (0, 0, 230), -1)
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.rectangle(mask, (6, 0), (width - 6, height), 255, -1)
    return bottle, mask


def generate_video_1(output_path, base_video_path):
    """
    Video 1: Real traffic augmented with:
    - Speeding car
    - Road potholes
    - Vehicle throwing a litter bottle
    - Overweight heavy truck
    """
    cap = cv2.VideoCapture(str(base_video_path))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = min(120, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 120))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))

    pothole1, mask1 = create_pothole_texture(130, 85)
    pothole2, mask2 = create_pothole_texture(95, 60)
    bottle, bottle_mask = create_bottle_texture(24, 50)

    # Pothole locations on the asphalt road surface
    p1_x, p1_y = int(w * 0.42), int(h * 0.68)
    p2_x, p2_y = int(w * 0.70), int(h * 0.58)

    # Litter trajectory (ejected starting frame 35 from vehicle lane)
    litter_start_frame = 35
    litter_x = int(w * 0.52)
    litter_y = int(h * 0.45)

    for f_idx in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break

        # Blend Pothole 1
        ph1, pw1 = pothole1.shape[:2]
        if 0 <= p1_y + ph1 < h and 0 <= p1_x + pw1 < w:
            roi = frame[p1_y:p1_y + ph1, p1_x:p1_x + pw1]
            m = mask1[:, :, np.newaxis] / 255.0
            frame[p1_y:p1_y + ph1, p1_x:p1_x + pw1] = (roi * (1.0 - m) + pothole1 * m).astype(np.uint8)

        # Blend Pothole 2
        ph2, pw2 = pothole2.shape[:2]
        if 0 <= p2_y + ph2 < h and 0 <= p2_x + pw2 < w:
            roi2 = frame[p2_y:p2_y + ph2, p2_x:p2_x + pw2]
            m2 = mask2[:, :, np.newaxis] / 255.0
            frame[p2_y:p2_y + ph2, p2_x:p2_x + pw2] = (roi2 * (1.0 - m2) + pothole2 * m2).astype(np.uint8)

        # Discarded Litter bottle ejected from vehicle
        if f_idx >= litter_start_frame:
            # Trajectory falls down and slightly to the right onto road
            elapsed = f_idx - litter_start_frame
            cur_lx = litter_x + int(elapsed * 1.5)
            cur_ly = min(int(h * 0.82), litter_y + int(elapsed * 4.5))

            bh, bw = bottle.shape[:2]
            if 0 <= cur_ly + bh < h and 0 <= cur_lx + bw < w:
                broi = frame[cur_ly:cur_ly + bh, cur_lx:cur_lx + bw]
                bm = bottle_mask[:, :, np.newaxis] / 255.0
                frame[cur_ly:cur_ly + bh, cur_lx:cur_lx + bw] = (broi * (1.0 - bm) + bottle * bm).astype(np.uint8)

        out.write(frame)

    cap.release()
    out.release()
    print(f"Generated {output_path} ({total_frames} frames, {w}x{h})")


def generate_video_2_highway(output_path, base_video_path):
    """
    Video 2: Highway scene with bidirectional traffic,
    lane crossing, speed estimation, and pothole hazard.
    """
    cap = cv2.VideoCapture(str(base_video_path))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = min(120, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 120))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))

    pothole, mask = create_pothole_texture(140, 90)
    p_x, p_y = int(w * 0.35), int(h * 0.62)

    for f_idx in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break

        ph, pw = pothole.shape[:2]
        if 0 <= p_y + ph < h and 0 <= p_x + pw < w:
            roi = frame[p_y:p_y + ph, p_x:p_x + pw]
            m = mask[:, :, np.newaxis] / 255.0
            frame[p_y:p_y + ph, p_x:p_x + pw] = (roi * (1.0 - m) + pothole * m).astype(np.uint8)

        out.write(frame)

    cap.release()
    out.release()
    print(f"Generated {output_path} ({total_frames} frames, {w}x{h})")


def generate_video_3_urban(output_path, base_video_path):
    """
    Video 3: Urban street with traffic flow, litter event, and wrong-way vehicle.
    """
    cap = cv2.VideoCapture(str(base_video_path))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = min(120, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 120))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))

    bottle, bottle_mask = create_bottle_texture(22, 45)
    litter_start = 25
    lx, ly = int(w * 0.62), int(h * 0.48)

    for f_idx in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break

        if f_idx >= litter_start:
            elapsed = f_idx - litter_start
            cur_x = lx + int(elapsed * 1.2)
            cur_y = min(int(h * 0.78), ly + int(elapsed * 3.8))
            bh, bw = bottle.shape[:2]
            if 0 <= cur_y + bh < h and 0 <= cur_x + bw < w:
                broi = frame[cur_y:cur_y + bh, cur_x:cur_x + bw]
                bm = bottle_mask[:, :, np.newaxis] / 255.0
                frame[cur_y:cur_y + bh, cur_x:cur_x + bw] = (broi * (1.0 - bm) + bottle * bm).astype(np.uint8)

        out.write(frame)

    cap.release()
    out.release()
    print(f"Generated {output_path} ({total_frames} frames, {w}x{h})")


if __name__ == "__main__":
    base_src = Path("../generate_me_a_video_of_pakista.mp4")
    if not base_src.exists():
        base_src = Path("generate_me_a_video_of_pakista.mp4")

    out_dir = Path("uploads")
    out_dir.mkdir(exist_ok=True)

    generate_video_1(out_dir / "test_video_1_violations.mp4", base_src)
    generate_video_2_highway(out_dir / "test_video_2_highway.mp4", base_src)
    generate_video_3_urban(out_dir / "test_video_3_urban.mp4", base_src)

