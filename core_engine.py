import cv2
import numpy as np
import math
import os

WIDTH = 1280
HEIGHT = 720
BLOCK_SIZE = 4
THRESHOLD = 127

COLS = WIDTH // BLOCK_SIZE
ROWS = HEIGHT // BLOCK_SIZE
BITS_PER_FRAME = COLS * ROWS

def bits_from_file(filename):
    """Generates a stream of bits (0 or 1) from a file."""
    with open(filename, 'rb') as f:
        while byte := f.read(1):
            val = int.from_bytes(byte, 'big')
            for i in range(7, -1, -1):
                yield (val >> i) & 1

def create_video(input_file, output_video):
    """Encodes a file into a compression-resistant video file."""
    print(f"🛠️ [ENGINE] Processing {input_file}...")
    bits_list = list(bits_from_file(input_file))
    file_size = len(bits_list) // 8
    
    # 32-bit header for file size
    size_bits = [int(b) for b in format(file_size, '032b')]
    bits = size_bits + bits_list
    total_bits = len(bits)
    
    frames_needed = math.ceil(total_bits / BITS_PER_FRAME)
    print(f"📦 [ENGINE] Storage: {file_size} bytes -> {frames_needed} frames")

    padding = (frames_needed * BITS_PER_FRAME) - total_bits
    bits += [0] * padding

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, 30, (WIDTH, HEIGHT), isColor=False)

    bit_idx = 0
    for f in range(frames_needed):
        frame = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
        for r in range(ROWS):
            for c in range(COLS):
                if bit_idx < len(bits):
                    x, y = c * BLOCK_SIZE, r * BLOCK_SIZE
                    if bits[bit_idx] == 1:
                        frame[y:y + BLOCK_SIZE, x:x + BLOCK_SIZE] = 255
                    bit_idx += 1
        out.write(frame)
    out.release()
    print(f"✅ [ENGINE] Video generated: {output_video}")
    return file_size

def read_video(input_video, output_file, original_size):
    """Decodes a video file back into a binary file."""
    print(f"🔍 [ENGINE] Scanning {input_video}...")
    cap = cv2.VideoCapture(input_video)
    recovered_bits = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        if len(frame.shape) == 3:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        for r in range(ROWS):
            for c in range(COLS):
                cx, cy = (c * BLOCK_SIZE) + (BLOCK_SIZE // 2), (r * BLOCK_SIZE) + (BLOCK_SIZE // 2)
                pixel_val = frame[cy, cx]
                recovered_bits.append(1 if pixel_val > THRESHOLD else 0)
    cap.release()

    # Skip 32-bit header and extract data
    data_bits = recovered_bits[32 : 32 + (original_size * 8)]
    bytes_list = bytearray()
    for i in range(0, len(data_bits), 8):
        byte_chunk = data_bits[i:i+8]
        val = 0
        for bit in byte_chunk: val = (val << 1) | bit
        bytes_list.append(val)

    with open(output_file, 'wb') as f:
        f.write(bytes_list)
    print(f"✅ [ENGINE] File recovered as {output_file}")