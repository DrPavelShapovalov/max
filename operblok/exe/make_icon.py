"""Иконка приложения (крест оперблока) — рисуется кодом, без внешних файлов."""
import sys
from PIL import Image, ImageDraw
S=256; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle([8,8,S-8,S-8],radius=56,fill=(11,17,23,255),outline=(57,208,200,255),width=10)
d.rounded_rectangle([S//2-22,52,S//2+22,S-52],radius=18,fill=(57,208,200,255))
d.rounded_rectangle([52,S//2-22,S-52,S//2+22],radius=18,fill=(57,208,200,255))
d.ellipse([S//2-30,S//2-30,S//2+30,S//2+30],fill=(11,17,23,255),outline=(242,179,61,255),width=12)
im.save(sys.argv[1],sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
