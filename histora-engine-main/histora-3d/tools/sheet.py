"""Contact sheet: python3 tools/sheet.py <dir> <out.jpg>"""
import sys, glob
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/*.jpg")); n = len(fs); cols = min(6, n); rows = (n + cols - 1) // cols
S = Image.new("RGB", (cols * 270, rows * 480))
for i, f in enumerate(fs): S.paste(Image.open(f).resize((270, 480)), ((i % cols) * 270, (i // cols) * 480))
S.save(sys.argv[2], quality=85); print(sys.argv[2], n)
