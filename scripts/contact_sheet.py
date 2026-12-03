# python3 contact_sheet.py <video.mp4> <out.jpg> t1 t2 t3 ...  — one strip of frames to eyeball a render
import sys, subprocess, os, tempfile
from PIL import Image
v, out, ts = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H = 270, 480; im = Image.new('RGB', (W * len(ts), H)); d = tempfile.mkdtemp()
for i, t in enumerate(ts):
    p = f'{d}/{i}.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', v, '-frames:v', '1', '-vf', f'scale={W}:{H}', p], check=True)
    im.paste(Image.open(p), (i * W, 0))
im.save(out, quality=85); print(out)
