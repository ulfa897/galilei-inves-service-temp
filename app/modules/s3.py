from configs import app_config
import boto3
from botocore.exceptions import ClientError

# Load config from environment
S3_REGION = app_config.S3_REGION
S3_BUCKET = app_config.S3_BUCKET

# Create S3 client (credentials auto-loaded from env)
s3 = boto3.client("s3", region_name=S3_REGION)


def upload_file(local_file_path: str, s3_key: str):
    """Upload file to S3"""
    try:
        s3.upload_file(local_file_path, S3_BUCKET, s3_key)
        print(f"Uploaded: {local_file_path} → s3://{S3_BUCKET}/{s3_key}")
    except ClientError as e:
        raise RuntimeError(f"Upload failed: {e}")


def download_file(s3_key: str, local_file_path: str):
    """Download file from S3"""
    try:
        s3.download_file(S3_BUCKET, s3_key, local_file_path)
        print(f"Downloaded: s3://{S3_BUCKET}/{s3_key} → {local_file_path}")
    except ClientError as e:
        raise RuntimeError(f"Download failed: {e}")


def delete_file(s3_key: str):
    """Delete file from S3"""
    try:
        s3.delete_object(Bucket=S3_BUCKET, Key=s3_key)
        print(f"Deleted: s3://{S3_BUCKET}/{s3_key}")
    except ClientError as e:
        raise RuntimeError(f"Delete failed: {e}")

