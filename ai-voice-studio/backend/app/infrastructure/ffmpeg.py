import shutil
import subprocess
from pathlib import Path


class FfmpegService:
    def __init__(self, executable: str = "ffmpeg") -> None:
        self.executable = executable

    def convert_to_wav(self, mp3_path: Path, wav_path: Path) -> None:
        command = [
            self.resolve_executable(),
            "-y",
            "-i",
            str(mp3_path),
            "-codec:a",
            "pcm_s16le",
            "-ar",
            "22050",
            str(wav_path),
        ]
        subprocess.run(command, check=True, capture_output=True)

    def convert_to_mp3(self, wav_path: Path, mp3_path: Path) -> None:
        command = [
            self.resolve_executable(),
            "-y",
            "-i",
            str(wav_path),
            "-codec:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(mp3_path),
        ]
        subprocess.run(command, check=True, capture_output=True)

    def post_process_audio(
        self,
        audio_path: Path,
        normalize: bool = True,
        reduce_noise: bool = True,
    ) -> None:
        if not normalize:
            return

        filters = ["loudnorm"]
        if reduce_noise:
            filters.append("afftdn")

        temp_path = audio_path.with_suffix(f".processed{audio_path.suffix}")
        command = [
            self.resolve_executable(),
            "-y",
            "-i",
            str(audio_path),
            "-af",
            ",".join(filters),
            str(temp_path),
        ]

        try:
            subprocess.run(command, check=True, capture_output=True)
            temp_path.replace(audio_path)
        except subprocess.CalledProcessError:
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)

    def resolve_executable(self) -> str:
        configured = Path(self.executable)
        if configured.is_absolute() and configured.suffix.lower() == ".exe":
            return str(configured)

        if configured.exists():
            return str(configured)

        resolved = shutil.which(self.executable)
        if resolved:
            return resolved

        winget_path = Path.home() / (
            "AppData/Local/Microsoft/WinGet/Packages/"
            "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/"
            "ffmpeg-8.1.1-full_build/bin/ffmpeg.exe"
        )
        try:
            if winget_path.exists():
                return str(winget_path)
        except PermissionError:
            return str(winget_path)

        raise FileNotFoundError("FFmpeg no esta disponible para exportar MP3.")
