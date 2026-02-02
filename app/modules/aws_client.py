import boto3
from botocore.exceptions import ClientError
from configs import app_config


class AWSClient:
    aws_config = app_config.aws
    @classmethod
    def get_secret_manager(cls):
        session = boto3.session.Session()
        client = session.client(
            "secretsmanager",
            aws_access_key_id= cls.aws_config.access_key_id,
            aws_secret_access_key=cls.aws_config.secret_access_key,
            region_name=cls.aws_config.region
        )
        try:
            get_secret_value_response = client.get_secret_value(
                SecretId=cls.aws_config.secret_manager_name
            )
        except ClientError as e:
            # For a list of exceptions thrown, see
            # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
            raise e

        secret = get_secret_value_response['SecretString']

        return secret
