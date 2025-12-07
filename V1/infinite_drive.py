import cv2
import numpy as np
import os
import math

WIDTH = 640
HEIGHT = 480
FPS = 30

def encode_file_to_video(input_file, output_video):
  print(f"Encoding {input_file} to {output_video}...")

  with open(input_file, 'rb') as f:
    data = f.read()

  file_size = len(data)
  data = file_size.to_bytes(4, byteorder='big') + data

  total_bytes = len(data)
  pixels_needed = math.ceil(total_bytes / 3)
  frames_needed = math.ceil(pixels_needed / (WIDTH * HEIGHT))

  print(f"Stats: {total_bytes} bytes -> {pixels_needed} pixels -> {frames_needed} frames")

  total_capacity = frames_needed * WIDTH * HEIGHT * 3
  padding = total_capacity - total_bytes
  data += b'\0' * padding

  nparr = np.frombuffer(data, dtype=np.uint8)
  frames_arr = nparr.reshape(frames_needed, HEIGHT, WIDTH, 3)

  fourcc = cv2.VideoWriter_fourcc(* 'FFV1')
  out = cv2.VideoWriter(output_video, fourcc, FPS, (WIDTH, HEIGHT))

  for frame in frames_arr:
    out.write(frame)

  out.release()
  print(f"Success! Video saved as: {output_video}")

def decode_video_to_file(input_video, output_file):
  print(f"Decoding {input_video} to {output_file}")

  cap = cv2.VideoCapture(input_video)
  
  all_data = bytearray()

  while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
      break
    all_data.extend(frame.tobytes())

    cap.release()

    file_size = int.from_bytes(all_data[:4], byteorder='big')
    print(f"Found Header. Original file size: {file_size} bytes")

    original_data = all_data[4:4 + file_size]

    with open(output_file, 'wb') as f:
      f.write(original_data)

    print(f"Success! Restored file saved as: {output_file}")

if __name__ == "__main__":
  secret_message = "This is a Top Secret Message for the Infinite Drive! " * 1000
  with open("secret.txt", "w") as f:
    f.write(secret_message)

  encode_file_to_video("secret.txt", "drive_storage.avi")

  print("Deleting original secret.txt file")
  os.remove("secret.txt")

  decode_video_to_file("drive_storage.avi", "restored_secret.txt")

  with open("restored_secret.txt", "r") as f:
    restored_message = f.read()
    if restored_message == secret_message:
      print("MAGIC CONFIRMED: The data survived the transformation!")
    else:
      print("ERROR: Data corruption detected.")