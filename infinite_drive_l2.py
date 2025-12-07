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
BYTES_PER_FRAME = BITS_PER_FRAME // 8


def bits_from_file(filename):
    with open(filename, 'rb') as f:
        while byte := f.read(1):
            val = int.from_bytes(byte, 'big')
            for i in range(7, -1, -1):
                yield (val >> i) & 1


def create_video(input_file, output_video):
    print(f"Processing {input_file} into {output_video}...")

    bits = list(bits_from_file(input_file))

    file_size = len(bits) // 8
    size_bits = [int(b) for b in format(file_size, '032b')]
    bits = size_bits + list(bits)

    total_bits = len(bits)
    frames_needed = math.ceil(total_bits / BITS_PER_FRAME)
    print(f"Storage{file_size} bytes -> {frames_needed} frames ")

    padding = (frames_needed * BITS_PER_FRAME) - total_bits
    bits += [0] * padding

    fourcc = cv2.VideoWriter_fourcc(* 'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, 30,
                          (WIDTH, HEIGHT), isColor=False)

    bit_index = 0
    for f in range(frames_needed):
        frame = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)

        for r in range(ROWS):
            for c in range(COLS):
                if bit_index < len(bits):
                  x = c * BLOCK_SIZE
                  y = r * BLOCK_SIZE
                  if bits[bit_index] == 1:
                    frame[y:y + BLOCK_SIZE, x:x + BLOCK_SIZE] = 255
                  bit_index += 1
        out.write(frame)
        if f % 10 == 0:
            print(f"Frame {f} rendered...")

    out.release()
    print("Video Generated Successfully.")


def read_video(input_video, output_file):
    print(f"Scanning {input_video}...")
    cap = cv2.VideoCapture(input_video)

    recovered_bits = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if len(frame.shape) == 3:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            for r in range(ROWS):
                for c in range(COLS):
                    center_x = (c * BLOCK_SIZE) + (BLOCK_SIZE // 2)
                    center_y = (r * BLOCK_SIZE) + (BLOCK_SIZE // 2)

                    pixel_val = frame[center_y, center_x]

                    bit = 1 if pixel_val > THRESHOLD else 0
                    recovered_bits.append(bit)
    cap.release()

    size_bits_arr = recovered_bits[:32]
    size_val = 0
    for bit in size_bits_arr:
        size_val = (size_val << 1) | bit

    print(f"Header says file is {size_val} bytes")

    data_bits = recovered_bits[32:32 + (size_val * 8)]

    bytes_list = bytearray()
    for i in range(0, len(data_bits), 8):
        byte_chunk = data_bits[i:i + 8]
        val = 0
        for bit in byte_chunk:
            val = (val << 1) | bit
        bytes_list.append(val)

    with open(output_file, 'wb') as f:
        f.write(bytes_list)
    print(f"File recovered successfully as {output_file}")


if __name__ == "__main__":
    with open("secret_lvl2.txt", "w") as f:
        f.write("This is a level 2 test." * 500)

    create_video("secret_lvl2.txt", "youtube_ready.mp4")

    read_video("youtube_ready.mp4", "restored_lvl2.txt")

    orig = open("secret_lvl2.txt", "r").read()
    new = open("restored_lvl2.txt", "r").read()
    print(f"Match: {orig == new}")
