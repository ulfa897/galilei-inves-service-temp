import fitz
import boto3
from configs import app_config

class PDF:

    s3_config = app_config.s3
    s3_client = boto3.client('s3')
    s3_resource = boto3.resource('s3')

    @classmethod
    def get_pdf_list_from_s3(cls, prefix: str):
        """Get PDF list from S3 bucket"""
        response = cls.s3_client.list_objects_v2(Bucket=cls.s3_config.bucket_name, Prefix=prefix)
        files = []
        for obj in response.get('Contents', []):
            key = obj['Key']
            if key.lower().endswith('.pdf'):
                files.append(key)
        return files

    @classmethod
    def download_pdf_from_s3(cls, s3_file_key):
        s3_response = cls.s3_client.get_object(Bucket=cls.s3_config.bucket_name, Key=s3_file_key)
        return s3_response['Body'].read()

    @classmethod
    def load_pdf_from_s3(cls, file):

        pdf = fitz.open(file)


# -- tambahin juga untuk move data yang udah di process, biar ketahuan yang mana aja
#
# def open_pdf:
#
# def extract_image_pdf: