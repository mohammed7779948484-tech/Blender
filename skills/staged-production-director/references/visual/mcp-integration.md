# Studio bridge

For a live scene, follow [studio-mcp](../../../studio-mcp/SKILL.md). Discover the current schemas via find_tools, then call mif_call. Inspect bl_file_info, bl_scene_info and bl_object_info. For camera proof, inspect bl_camera_subject_framing and bl_camera_occlusion_report, then capture a preview with bl_render_still to a fresh path. Keep originals intact. For a saved file, run [blender-core](../../../blender-core/SKILL.md) tools in a separate process.

Record the reference, lens, resolution, view transform, frame, baseline and one changed variable. Compare at matching settings. Verify a new save by reopening it independently.
