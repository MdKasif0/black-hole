import bpy

def setup_fast_render_video():
    scene = bpy.context.scene
    
    # 1. Camera Setup
    if scene.camera is None:
        cam_data = bpy.data.cameras.new(name="Cinematic_Camera")
        cam_obj = bpy.data.objects.new("Cinematic_Camera", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj
        
        cam_obj.location = (0, -25, 7.5)
        cam_obj.rotation_euler = (1.28, 0, 0)
        cam_data.lens = 50
        
    # 2. Cycles Fast Optimization Configuration
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, 'denoiser'):
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    
    # Resolution (1280x720 720p HD for fast rendering)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    
    # Frame range: 1 to 90 (3 seconds of smooth simulation)
    scene.frame_start = 1
    scene.frame_end = 90
    
    # 3. FFmpeg Output Settings
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    scene.render.ffmpeg.ffmpeg_preset = 'ULTRAFAST'
    
    output_path = "/Users/mdkasifuddin/Developer/Web/Black Hole/kerr_black_hole_simulation.mp4"
    scene.render.filepath = output_path
    
    print(f"[FAST OPTIMIZATION COMPLETE] Configured output path: {output_path}")
    bpy.ops.wm.save_as_mainfile(filepath="/Users/mdkasifuddin/Developer/Web/Black Hole/kerr_black_hole_simulation.blend")

if __name__ == "__main__":
    setup_fast_render_video()
