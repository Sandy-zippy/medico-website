# Construction page clips in HD (23 Dec 2026)
Recut from the raw Medico IG reels (branch assets/construction-footage-2026-12-08, _footage/raw, 720x1280 native),
shot lists in edl-final-*.json (clip frame range, reel, raw offset, crop y). build.py crops 720x480,
updir.py upscales with Real-ESRGAN realesr-general-x4v3 (CPU) then Lanczos to 1920x1280, compose.py redraws
labels at HD, finish.sh encodes mp4/webm/poster/anim.webp. Replaces con-{build,mill,trades} 720x480.
