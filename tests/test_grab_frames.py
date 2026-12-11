from pathlib import Path

import grab_frames


def test_ffmpeg_cmd_exact():
    assert grab_frames.ffmpeg_cmd(Path("/v/03.mp4"), "00:03:12", Path("/f/frame-00-03-12.jpg")) == [
        "ffmpeg", "-y", "-ss", "00:03:12", "-i", "/v/03.mp4", "-frames:v", "1", "-q:v", "2", "/f/frame-00-03-12.jpg",
    ]


def test_frame_name():
    assert grab_frames.frame_name("00:03:12") == "frame-00-03-12.jpg"
    assert grab_frames.frame_name("1:05") == "frame-1-05.jpg"
