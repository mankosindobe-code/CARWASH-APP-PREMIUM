
import flet_camera as fc


def create_camera():
    """Create the licence-disc camera preview."""
    return fc.Camera(
        expand=True,
        preview_enabled=True,
    )


async def get_available_cameras(camera):
    """Find cameras available on the device."""
    return await camera.get_available_cameras()


async def start_camera(camera, camera_description):
    """Initialize the selected camera."""
    await camera.initialize(
        description=camera_description,
        resolution_preset=fc.ResolutionPreset.MEDIUM,
        enable_audio=False,
        image_format_group=fc.ImageFormatGroup.JPEG,
    )


async def capture_license_disc(camera):
    """Capture a licence-disc photograph."""
    photo = await camera.take_picture()

    if not photo:
        raise RuntimeError("Photo capture failed.")

    return photo


async def stop_camera(camera):
    """Stop the camera preview."""
    if camera is not None:
        await camera.dispose()
