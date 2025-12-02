"""MinIO Service for object storage."""

import logging
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from minio import Minio
from minio.error import S3Error

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_minio_client: Minio | None = None


def _get_minio_client() -> Minio:
    """Get or create MinIO client."""
    global _minio_client
    if _minio_client is None:
        _minio_client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
    return _minio_client


class MinIOService:
    """Service for MinIO object storage operations."""

    @staticmethod
    async def ensure_bucket_exists() -> None:
        """Ensure invoice bucket exists."""
        client = _get_minio_client()
        bucket_name = settings.minio_bucket_name

        try:
            if not client.bucket_exists(bucket_name):
                client.make_bucket(bucket_name)
                logger.info(f"Created bucket: {bucket_name}")
        except S3Error as e:
            logger.error(f"Failed to ensure bucket exists: {e}")
            raise

    @staticmethod
    async def upload_file(file_path: str | Path, object_name: str | None = None) -> str:
        """
        Upload file to MinIO.

        Args:
            file_path: Path to file to upload
            object_name: Object name in bucket (optional, will generate if not provided)

        Returns:
            Object name in bucket
        """
        client = _get_minio_client()
        bucket_name = settings.minio_bucket_name

        await MinIOService.ensure_bucket_exists()

        if object_name is None:
            object_name = f"{uuid4()}/{Path(file_path).name}"

        try:
            client.fput_object(bucket_name, object_name, str(file_path))
            logger.info(f"Uploaded file to MinIO: {object_name}")
            return object_name
        except S3Error as e:
            logger.error(f"Failed to upload file to MinIO: {e}")
            raise

    @staticmethod
    async def upload_file_bytes(file_bytes: bytes, object_name: str, content_type: str = "image/jpeg") -> str:
        """
        Upload file bytes to MinIO.

        Args:
            file_bytes: File bytes
            object_name: Object name in bucket
            content_type: Content type

        Returns:
            Object name in bucket
        """
        import io

        client = _get_minio_client()
        bucket_name = settings.minio_bucket_name

        await MinIOService.ensure_bucket_exists()

        try:
            file_obj = io.BytesIO(file_bytes)
            client.put_object(bucket_name, object_name, file_obj, length=len(file_bytes), content_type=content_type)
            logger.info(f"Uploaded file bytes to MinIO: {object_name}")
            return object_name
        except S3Error as e:
            logger.error(f"Failed to upload file bytes to MinIO: {e}")
            raise

    @staticmethod
    async def get_file_url(object_name: str, expires_in_seconds: int = 3600) -> str:
        """
        Get presigned URL for file.

        Args:
            object_name: Object name in bucket
            expires_in_seconds: URL expiration time

        Returns:
            Presigned URL
        """
        client = _get_minio_client()
        bucket_name = settings.minio_bucket_name

        try:
            # Convert seconds to timedelta for MinIO client
            expires_timedelta = timedelta(seconds=expires_in_seconds)
            url = client.presigned_get_object(bucket_name, object_name, expires=expires_timedelta)
            return url
        except S3Error as e:
            logger.error(f"Failed to get file URL: {e}")
            raise

