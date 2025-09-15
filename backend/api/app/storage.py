import botocore
import boto3
from botocore.client import Config
from .config import settings

_session = boto3.session.Session()
_s3 = _session.client(
    "s3",
    endpoint_url=settings.s3_endpoint,
    aws_access_key_id=settings.s3_access_key,
    aws_secret_access_key=settings.s3_secret_key,
    region_name=settings.s3_region,
    config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
)

def ensure_bucket():
    try:
        _s3.head_bucket(Bucket=settings.s3_bucket)
    except botocore.exceptions.ClientError:
        _s3.create_bucket(Bucket=settings.s3_bucket)

def put_bytes(key: str, data: bytes, content_type: str | None = None) -> None:
    _s3.put_object(Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=content_type or "application/octet-stream")

def get_bytes(key: str) -> bytes:
    resp = _s3.get_object(Bucket=settings.s3_bucket, Key=key)
    return resp["Body"].read()

def presign_url(key: str, expires: int = 600) -> str:
    return _s3.generate_presigned_url(
        ClientMethod="get_object",
        Params={"Bucket": settings.s3_bucket, "Key": key},
        ExpiresIn=expires,
    )

def delete_object(key: str) -> None:
    _s3.delete_object(Bucket=settings.s3_bucket, Key=key)