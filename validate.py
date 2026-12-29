import json,subprocess,pathlib
p=pathlib.Path('out/park-transformation.mp4')
assert p.is_file()
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
video=info['streams'][0]
assert (video['width'],video['height'])==(720,1280)
assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
assert abs(float(info['format']['duration'])-16)<.10
assert video['r_frame_rate']=='24/1'
assert int(video['nb_frames'])==384
subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','null','-'],check=True)
print('PASS: 720x1280, H.264, 16 seconds, 24 fps, 384 frames, full decode')
print('Size bytes:',p.stat().st_size)
