# Infinite Drive: A YouTube-Based Steganographic File System

**Disclaimer:** This project is for **educational purposes only**. Using YouTube for data storage violates the YouTube Terms of Service. The author does not condone the use of this software for actual data storage or any activities that violate platform policies.

## 🚀 Overview
Infinite Drive is a "proof-of-concept" application that explores the intersection of **Steganography** and **Cloud API Orchestration**. It allows a user to convert any binary file into a series of video frames, which are then uploaded to YouTube as unlisted videos.

### How it Works
1. **Encoding:** The `core_engine` converts binary data into high-contrast black and white pixel blocks (bits).
2. **Video Synthesis:** These blocks are rendered into an MP4 video file using OpenCV.
3. **Cloud Storage:** The video is uploaded to YouTube via the Data API v3.
4. **Indexing:** Metadata (Video ID and original file size) is stored in a local SQLite database.
5. **Retrieval:** The system uses `yt-dlp` to download the video, then scans the frames to reconstruct the original binary file.

## 🛠️ Technical Stack
- **Language:** Python 3.x
- **Computer Vision:** OpenCV (`cv2`) & NumPy
- **APIs:** Google Client Library (YouTube Data API v3)
- **Database:** SQLite3
- **Download Engine:** `yt-dlp`

## 📦 Installation
1. Clone the repository:
   ```bash
   git clone [https://github.com/your-username/infinite-drive.git](https://github.com/your-username/infinite-drive.git)
   ```

2. Install dependencies:
```bash
pip install opencv-python numpy google-api-python-client google-auth-oauthlib yt-dlp
```


3. Set up Google Cloud:
* Create a project in the [Google Cloud Console](https://console.cloud.google.com/).
* Enable the **YouTube Data API v3**.
* Create OAuth 2.0 Credentials (Desktop App).
* Download the JSON and save it as `client_secrets.json` in the root folder.
* **Important:** Add your email as a **Test User** in the OAuth Consent Screen.



## 🚦 Usage

To encode and upload a file:

```bash
python main.py

```

## ⚖️ Ethics & Legality

This project was developed to understand the limits of data encoding and API interactions. Please note:

* **ToS Violation:** Automated uploading/downloading and non-video data storage violate YouTube's ToS.
* **Account Risk:** Running this on a personal account may lead to API quota revocation or account suspension.

```