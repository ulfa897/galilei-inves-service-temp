import json
import boto3
from configs import app_config
from .aws_client import AWSClient
from google.oauth2 import service_account
from anthropic import AnthropicVertex, AsyncAnthropicVertex



class Vertex:
    s3_client = boto3.client('s3')
    s3_resource = boto3.resource('s3')
    vertex = app_config.vertex

    @classmethod
    def get_vertex_cred(cls):
        cred = AWSClient.get_secret_manager()
        cred_json = json.loads(cred)
        return cred_json

    @classmethod
    def get_vertex_cred_local(cls):
        cred_file = cls.vertex.local_s3_cred_path
        with open(cred_file, 'r') as f:
            cred_json = json.load(f)
        return cred_json

    @classmethod
    def client(cls):
        # vertex_json = cls.get_vertex_cred_local()
        vertex_json = cls.get_vertex_cred()
        vertex_credentials = service_account.Credentials.from_service_account_info(vertex_json,
                                                                                   scopes=["https://www.googleapis.com/auth/cloud-platform"])
        client_vertex = AnthropicVertex(
            project_id=cls.vertex.project_id,
            region=cls.vertex.region,
            credentials=vertex_credentials  # Pass the loaded credentials here
        )

        return client_vertex

    @classmethod
    async def aclient(cls):
        # vertex_json = cls.get_vertex_cred_local()
        vertex_json = cls.get_vertex_cred()
        vertex_credentials = service_account.Credentials.from_service_account_info(vertex_json,
                                                                                   scopes=["https://www.googleapis.com/auth/cloud-platform"])
        client_vertex = AsyncAnthropicVertex(
            project_id=cls.vertex.project_id,
            region=cls.vertex.region,
            credentials=vertex_credentials  # Pass the loaded credentials here
        )

        return client_vertex
