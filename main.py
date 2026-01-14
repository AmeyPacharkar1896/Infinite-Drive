import os
import time
import core_engine
import youtube_api
import local_db

INPUT_FILE = "my_secret_file.txt"
TEMP_VIDEO_FILE = "youtube_ready.mp4"
RESTORED_FILE = "restored_file.txt"

def run_upload_workflow(source_path):
    local_db.initialize_db()
    size = core_engine.create_video(source_path, TEMP_VIDEO_FILE)
    service = youtube_api.authenticate_youtube()
    v_id = youtube_api.upload_video_to_youtube(service, TEMP_VIDEO_FILE, f"InfiniteDrive_{source_path}", size)
    local_db.record_upload(source_path, size, v_id)
    os.remove(TEMP_VIDEO_FILE)
    return v_id, size

def run_download_workflow(v_id, size, output):
    print("\n--- DECODE WORKFLOW ---")
    tmp = "downloaded_video.mp4"
    if youtube_api.download_video_from_youtube(v_id, tmp):
        core_engine.read_video(tmp, output, size)
        os.remove(tmp)
        # Verification
        orig = open(INPUT_FILE, "r").read()
        new = open(output, "r").read()
        print("\n🎉 SUCCESS!" if orig == new else "\n⚠️ CORRUPTION!")

if __name__ == "__main__":
    # Create test data
    with open(INPUT_FILE, "w") as f: f.write("Infinite Drive Test Data " * 500)
    
    # Upload
    uploaded_id, size = run_upload_workflow(INPUT_FILE)
    
    # Smart Polling
    if uploaded_id:
        service = youtube_api.authenticate_youtube()
        start = time.time()
        while (time.time() - start) < 300: # 5 min timeout
            status = youtube_api.check_video_status(service, uploaded_id)
            print(f"🔍 Status: {status}")
            if status == 'ready':
                print("⏳ CDN Insurance Delay (15s)...")
                time.sleep(15)
                run_download_workflow(uploaded_id, size, RESTORED_FILE)
                break
            time.sleep(10)