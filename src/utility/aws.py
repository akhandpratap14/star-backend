import aioboto3
from fastapi import UploadFile
from datetime import datetime
from src.config import settings


async def upload_user_image(user_id: int, file: UploadFile) -> str:
    """
    Uploads user profile image to S3 (async), deletes previous profile image if exists
    """
    file_extension = file.filename.split(".")[-1].lower()
    key = f"users/{user_id}/profile.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:

        response = await s3.list_objects_v2(
            Bucket=settings.S3_BUCKET,
            Prefix=f"users/{user_id}/profile."
        )
        if "Contents" in response:
            for obj in response["Contents"]:
                await s3.delete_object(Bucket=settings.S3_BUCKET, Key=obj["Key"])

        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(file_extension, "application/octet-stream")

        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ContentType": content_type})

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
        
        file_extension = file.filename.split(".")[-1].lower()

        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(file_extension, "application/octet-stream")

        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ContentType": content_type})

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

async def delete_s3_file(file_url: str) -> None:
    """
    Deletes a file from S3 given its full URL.
    """

    bucket_url = f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/"
    if not file_url.startswith(bucket_url):
        raise ValueError("Invalid S3 URL")

    key = file_url[len(bucket_url):]  

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION,
    ) as s3:
        await s3.delete_object(Bucket=settings.S3_BUCKET, Key=key)

async def upload_merchant_image(merchant_id: int, file: UploadFile) -> str:
    """
    Uploads merchant profile image to S3 (async), deletes previous profile image if exists
    """
    file_extension = file.filename.split(".")[-1].lower()
    key = f"merchants/{merchant_id}/profile.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:

        response = await s3.list_objects_v2(
            Bucket=settings.S3_BUCKET,
            Prefix=f"merchants/{merchant_id}/profile." 
        )
        if "Contents" in response:
            for obj in response["Contents"]:
                await s3.delete_object(Bucket=settings.S3_BUCKET, Key=obj["Key"])

        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(file_extension, "application/octet-stream")

        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ContentType": content_type})

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

async def upload_reward_image(reward_id: int, file: UploadFile) -> str:
    """
    Uploads reward image to S3 (async), deletes previous reward image if exists
    """
    file_extension = file.filename.split(".")[-1].lower()
    key = f"rewards/{reward_id}/reward.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:

        # delete old reward image(s) if exists
        response = await s3.list_objects_v2(
            Bucket=settings.S3_BUCKET,
            Prefix=f"rewards/{reward_id}/reward."
        )
        if "Contents" in response:
            for obj in response["Contents"]:
                await s3.delete_object(Bucket=settings.S3_BUCKET, Key=obj["Key"])

        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(file_extension, "application/octet-stream")

        await s3.upload_fileobj(file.file, settings.S3_BUCKET, key, ExtraArgs={"ContentType": content_type})

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

async def upload_issue_image(issue_id: int, file: UploadFile) -> str:
    """
    Uploads issue image to S3 (async), deletes previous issue image if exists
    """
    file_extension = file.filename.split(".")[-1].lower()
    key = f"issues/{issue_id}/issue.{file_extension}"

    session = aioboto3.Session()
    async with session.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY,
        aws_secret_access_key=settings.AWS_SECRET_KEY,
        region_name=settings.AWS_REGION
    ) as s3:

        # delete old issue image(s) if exists
        response = await s3.list_objects_v2(
            Bucket=settings.S3_BUCKET,
            Prefix=f"issues/{issue_id}/issue."
        )
        if "Contents" in response:
            for obj in response["Contents"]:
                await s3.delete_object(Bucket=settings.S3_BUCKET, Key=obj["Key"])

        # infer content type from extension
        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(file_extension, "application/octet-stream")

        # upload new file
        await s3.upload_fileobj(
            file.file,
            settings.S3_BUCKET,
            key,
            ExtraArgs={"ContentType": content_type}
        )

    return f"https://{settings.S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

