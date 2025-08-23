import aioboto3
from fastapi import UploadFile
from datetime import datetime
from src.config import settings


async def upload_user_image(user_id: int, file: UploadFile) -> str:
    """
    Uploads user profile image to S3 (async)
    """
    file_extension = file.filename.split(".")[-1]
    key = f"users/{user_id}/profile.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:
        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ACL": "public-read"})

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"


async def upload_bill_image(user_id: int, file: UploadFile) -> str:
    """
    Uploads user bill image to S3 (async)
    """
    file_extension = file.filename.split(".")[-1]
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    key = f"users/{user_id}/bills/bill_{timestamp}.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:
        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ACL": "public-read"})

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

async def delete_s3_file(file_url: str) -> None:
    """
    Deletes a file from S3 given its full URL.
    """
    # Extract the key from the URL
    bucket_url = f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/"
    if not file_url.startswith(bucket_url):
        raise ValueError("Invalid S3 URL")

    key = file_url[len(bucket_url):]  # get path after bucket URL

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION,
    ) as s3:
        await s3.delete_object(Bucket=settings.S3_BUCKET, Key=key)
