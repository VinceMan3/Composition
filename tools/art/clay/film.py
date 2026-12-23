"""Numbered pictures (0001.png, 0002.png ...) into a video, as they are: python film.py folder out.mp4 [frames per second]
Uses Blender's own video writer, so nothing else has to be installed."""
import bpy, os, sys, glob
from PIL import Image

def film(folder, to, fps=30):
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(folder, '[0-9][0-9][0-9][0-9].png')))
    sc = bpy.data.scenes.new('film'); r = sc.render; r.resolution_x, r.resolution_y = Image.open(os.path.join(folder, names[0])).size
    r.resolution_percentage = 100; r.fps = int(fps); sc.view_settings.view_transform = 'Standard'
    ed = sc.sequence_editor_create(); strip = (ed.strips if hasattr(ed, 'strips') else ed.sequences).new_image('him', os.path.join(os.path.abspath(folder), names[0]), 1, 1)
    for n in names[1:]: strip.elements.append(n)
    strip.frame_final_duration = len(names); sc.frame_start, sc.frame_end = 1, len(names)
    if hasattr(r.image_settings, 'media_type'): r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'; ff = r.ffmpeg; ff.format = 'MPEG4'; ff.codec = 'H264'; ff.constant_rate_factor = 'HIGH'
    r.filepath = os.path.abspath(to); bpy.ops.render.render(animation=True, scene='film')

if __name__ == '__main__': film(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 30); print('film: done', sys.argv[2])
