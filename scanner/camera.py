
import flet_camera as fc


def create_camera():
    return fc.Camera(
        expand=True,
        preview_enabled=True,
    )


async def get_available_cameras(camera):
    return await camera.get_available_cameras()


async def start_camera(camera, camera_description):
    await camera.initialize(
        description=camera_description,
        resolution_preset=fc.ResolutionPreset.MEDIUM,
        enable_audio=False,
        image_format_group=fc.ImageFormatGroup.JPEG,
    )


async def capture_license_disc(camera):
    photo = await camera.take_picture()

    if not photo:
        raise RuntimeError("Photo capture failed.")

    return photo


async def stop_camera(camera):
    if camera is not None:
        await camera.pause_preview()
