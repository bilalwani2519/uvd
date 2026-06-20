from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os
import uuid

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/info", methods=["POST"])
def info():
    url = request.form["url"]

    try:
        with yt_dlp.YoutubeDL({}) as ydl:
            data = ydl.extract_info(url, download=False)

        formats = []
        seen = set()

        for f in data.get("formats", []):

            height = f.get("height")
            format_id = f.get("format_id")

            if (
                height
                and f.get("vcodec") != "none"
                and format_id
            ):
                quality = f"{height}p"

                if quality not in seen:
                    seen.add(quality)

                    formats.append({
                        "format_id": format_id,
                        "quality": quality
                    })

        formats.sort(
            key=lambda x: int(x["quality"].replace("p", "")),
            reverse=True
        )

        return jsonify({
            "success": True,
            "title": data.get("title"),
            "thumbnail": data.get("thumbnail"),
            "duration": data.get("duration"),
            "formats": formats
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        })


@app.route("/download", methods=["POST"])
def download():

    url = request.form["url"]
    selected_format = request.form["format"]

    unique_name = str(uuid.uuid4())

    try:

        if selected_format == "mp3":

            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": f"{DOWNLOAD_DIR}/{unique_name}.%(ext)s",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
                "quiet": True
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            filepath = os.path.join(
                DOWNLOAD_DIR,
                f"{unique_name}.mp3"
            )

        else:

            ydl_opts = {
                "format": selected_format,
                "outtmpl": f"{DOWNLOAD_DIR}/{unique_name}.%(ext)s",
                "quiet": True
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)

            ext = info.get("ext", "mp4")

            filepath = os.path.join(
                DOWNLOAD_DIR,
                f"{unique_name}.{ext}"
            )

        if not os.path.exists(filepath):
            return "Downloaded file not found."

        return send_file(
            filepath,
            as_attachment=True
        )

    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)