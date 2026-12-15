import importlib.util, json, shutil, sys
print(json.dumps({'python':sys.version.split()[0], 'cairocffi':importlib.util.find_spec('cairocffi') is not None, 'ffmpeg':shutil.which('ffmpeg'), 'ffprobe':shutil.which('ffprobe'), 'blender':shutil.which('blender'), 'houdini':shutil.which('houdini')},indent=2))
