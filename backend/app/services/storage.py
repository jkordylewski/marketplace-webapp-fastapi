import uuid

import boto3

from app.core.config import settings

ALLOWED_CONTENT_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


class UnsupportedImageError(Exception):
    pass


def _client():
    # R2's S3-compatible endpoint is derived from the account id; the
    # public URL images are served from (r2_public_url) is a separate,
    # user-facing domain and never used for API calls.
    return boto3.client(
        "s3",
        endpoint_url=f"https://{settings.r2_account_id}.r2.cloudflarestorage.com",
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        region_name="auto",
    )


def upload_listing_image(listing_id: int, content_type: str, data: bytes) -> str:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise UnsupportedImageError(f"Unsupported image type: {content_type}")
    if len(data) > MAX_IMAGE_BYTES:
        raise UnsupportedImageError("Image exceeds the 5MB size limit")

    extension = ALLOWED_CONTENT_TYPES[content_type]
    key = f"listings/{listing_id}/{uuid.uuid4()}.{extension}"

    _client().put_object(
        Bucket=settings.r2_bucket_name,
        Key=key,
        Body=data,
        ContentType=content_type,
    )
    return f"{settings.r2_public_url}/{key}"


def delete_listing_image(url: str) -> None:
    # Inverse of the join in upload_listing_image.
    key = url.removeprefix(f"{settings.r2_public_url}/")
    _client().delete_object(Bucket=settings.r2_bucket_name, Key=key)
