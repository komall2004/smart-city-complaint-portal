from PIL import Image
import os

def check_image_authenticity(image_path):

    try:
        img = Image.open(image_path)

        exif = img.getexif()

        # check metadata
        if not exif or len(exif) == 0:
            return "Suspicious - No Camera Metadata"

        camera = exif.get(272)
        software = exif.get(305)

        if software:
            return "Edited Image (Possible)"

        if camera:
            return f"Real Photo (Camera: {camera})"

        return "Suspicious Image"

    except:
        return "Authentication Failed"