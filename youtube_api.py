import os
import subprocess
import time
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube.readonly']
CLIENT_SECRETS_FILE = 'client_secrets.json'

def authenticate_youtube():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('youtube', 'v3', credentials=creds)

def upload_video_to_youtube(service, filename, title, file_size):
    body = {
        'snippet': {'title': title, 'description': f"Data: {file_size} bytes", 'categoryID': '22'},
        'status': {'privacyStatus': 'unlisted', 'selfDeclaredMadeForKids': False}
    }
    media = MediaFileUpload(filename, chunksize=-1, resumable=True)
    response = service.videos().insert(part='snippet,status', body=body, media_body=media).execute()
    return response.get('id')

def check_video_status(service, video_id):
    response = service.videos().list(part='status', id=video_id).execute()
    if not response.get("items"): return 'failed'
    status = response["items"][0]["status"]
    if status.get("uploadStatus") == "uploaded":
        return 'ready' if status.get('processingProgress') is None else 'processing'
    return 'failed'

def download_video_from_youtube(video_id, temp_output_path):
    print(f"⬇️ [API] Downloading via yt-dlp: {video_id}")
    url = f"https://www.youtube.com/watch?v={video_id}"
    # Added --cookies flag for unlisted/private access
    command = ['yt-dlp', '--cookies', 'cookies.txt', '--format', 'bestvideo', '--output', temp_output_path, url]
    
    try:
        subprocess.run(command, check=True, capture_output=True)
        # Handle yt-dlp auto-extension renaming
        if not os.path.exists(temp_output_path) and os.path.exists(f"{temp_output_path}.mp4"):
            os.rename(f"{temp_output_path}.mp4", temp_output_path)
        return os.path.exists(temp_output_path)
    except Exception as e:
        print(f"🛑 [API] Download Failed: {e}")
        return False