"""Download Chroma's default ONNX model with resumable HTTP range chunks."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
import time
import httpx
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2
from tools.study_db import PROJECT_DIR


URL = ONNXMiniLM_L6_V2.MODEL_DOWNLOAD_URL
EXPECTED_SHA256 = ONNXMiniLM_L6_V2._MODEL_SHA256
OUT_DIR = PROJECT_DIR / "artifacts" / "chroma_models"
ARCHIVE = OUT_DIR / ONNXMiniLM_L6_V2.ARCHIVE_FILENAME
PARTS = OUT_DIR / "download_parts"
WORKERS = 8


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    with httpx.Client(follow_redirects=True, timeout=180) as client:
        head = client.head(URL)
        head.raise_for_status()
        total = int(head.headers["content-length"])
        if head.headers.get("accept-ranges", "").lower() != "bytes":
            raise RuntimeError("Model host does not support ranged downloads.")

        count = WORKERS
        ranges = []
        for index in range(count):
            start = total * index // count
            end = total * (index + 1) // count - 1
            ranges.append((index, start, end))

        def fetch(item):
            index, start, end = item
            path = PARTS / f"part_{index:02d}.bin"
            expected_size = end - start + 1
            if path.exists() and path.stat().st_size == expected_size:
                return index
            for attempt in range(5):
                try:
                    response = client.get(URL, headers={"Range": f"bytes={start}-{end}"})
                    response.raise_for_status()
                    if response.status_code != 206 or len(response.content) != expected_size:
                        raise RuntimeError(f"Range {index} returned incomplete data.")
                    path.write_bytes(response.content)
                    return index
                except (httpx.HTTPError, RuntimeError):
                    if attempt == 4:
                        raise
                    time.sleep(attempt + 1)

        done = 0
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = [pool.submit(fetch, item) for item in ranges]
            for future in as_completed(futures):
                future.result()
                done += 1
                print(f"Downloaded chunk {done}/{count}", flush=True)

    with ARCHIVE.open("wb") as output:
        for index in range(WORKERS):
            output.write((PARTS / f"part_{index:02d}.bin").read_bytes())
    digest = sha256(ARCHIVE.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        ARCHIVE.unlink(missing_ok=True)
        raise RuntimeError("Downloaded model failed SHA-256 verification.")
    for path in PARTS.glob("*.bin"):
        path.unlink()
    PARTS.rmdir()
    print(f"Verified model archive: {ARCHIVE}")


if __name__ == "__main__":
    main()
