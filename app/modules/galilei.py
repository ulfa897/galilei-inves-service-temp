import re
import json
import aiohttp
import requests

from collections import defaultdict
from loguru import logger

from configs import app_config


class GalileiResult(object):
    def __init__(self, status_code: int = 500, data: dict = None):
        self.status_code: int = status_code
        self.data: dict = data or defaultdict()
        self._outputs: dict | str = {}  # dict for workflow

    @property
    def outputs(self) -> dict | str:  # dict for workflow
        return self._outputs

    @outputs.setter
    def outputs(self, value: dict | str):
        self._outputs = value


class Galilei:
    config = app_config.galilei
    reg_status_code_json_decode = re.compile(r"^(\d{3}), message=([\'\"])(.+?)\2,")
    reg_status_code_galilei = re.compile(r"\{'error': \{'code': '(\d{3})', 'message':")

    @classmethod
    def invoke_workflow(cls, access_token: str, payload: dict) -> GalileiResult:
        result_obj = GalileiResult()
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

        url = f'{cls.config.url}/v1/workflows/run'
        response = requests.post(url, headers=headers, json=payload, verify=False)

        try:
            result = json.loads(response.text)
        except json.JSONDecodeError as e:
            logger.error(f"{response.status_code} - {e}")
            result_obj.outputs = response.text
            m = cls.reg_status_code_json_decode.search(str(e))
            if m:
                result_obj.status_code = int(m.group(1))
                result_obj.outputs = f"{m.group(3)}:\n{result_obj.outputs}"
            else:
                result_obj.status_code = response.status_code
            logger.warning(f"Response status code: {result_obj.status_code}")

        else:
            result_obj.status_code = result.get('status', response.status_code)

            # if there is `status` key (usually 400), then failed, e.g:
            # {"code": "invalid_param", "message": "Invalid file url", "status": 400}
            if 'status' in result and result['status'] != 200:
                logger.warning(f"Galilei failed response: {json.dumps(result, indent=4)}")
                result_obj.outputs = result['message']

            # if success, result['data']['outputs'] is the dict output of the end workflow node
            elif result['data']['status'] == 'succeeded':
                result_obj.data = result['data']
                result_obj.outputs = result['data']['outputs']

            # if failed, result['data']['outputs'] is None, return the error message in result['data']['error']
            elif result['data']['status'] == 'failed':
                # forward the status code only, do not parse the error message, it has been used already.
                # - Node LLM run failed: [azure_openai] Rate Limit Error, Error code: 429 - {'error': {'code': '429', 'message': 'Requests to the ChatCompletions_Create Operation under Azure OpenAI API version 2024-02-01 have exceeded token rate limit of your current OpenAI S0 pricing tier. Please retry after 60 seconds. Please go here: https://aka.ms/oai/quotaincrease if you would like to further increase the default rate limit.'}}
                m = cls.reg_status_code_galilei.search(result['data']['error'])
                if m:
                    result_obj.status_code = int(m.group(1))
                elif result_obj.status_code == 200:
                    result_obj.status_code = 500
                result_obj.outputs = result['data']['error']
                logger.warning(f"Response status code: {result_obj.status_code}")
                logger.debug(f"Galilei failed payload: {json.dumps(payload, indent=4)}")
                logger.warning(f"Galilei failed response: {json.dumps(result, indent=4)}")

            else:
                raise ValueError(f"Unhandled Galilei response.")

        return result_obj


    @classmethod
    async def ainvoke_workflow(cls, access_token: str, payload: dict) -> GalileiResult:
        result_obj = GalileiResult()
        async with aiohttp.ClientSession(cls.config.url) as session:
            async with session.post(
                "/v1/workflows/run",
                headers={
                    "Authorization": f"Bearer {access_token}",
                },
                json=payload,
                ssl=cls.config.ssl,
                verify_ssl=False
            ) as response:
                try:
                    result = await response.json()

                except aiohttp.ContentTypeError as e:
                    logger.error(f"{response.status} - {e}")
                    result_obj.outputs = await response.text()
                    m = cls.reg_status_code_json_decode.search(str(e))
                    if m:
                        result_obj.status_code = int(m.group(1))
                        result_obj.outputs = f"{m.group(3)}:\n{result_obj.outputs}"
                    else:
                        result_obj.status_code = response.status
                    logger.warning(f"Response status code: {result_obj.status_code}")

                else:
                    result_obj.status_code = result.get('status', response.status)

                    # if there is `status` key (usually 400), then failed, e.g:
                    # {"code": "invalid_param", "message": "Invalid file url", "status": 400}
                    if 'status' in result and result['status'] != 200:
                        logger.warning(f"Galilei failed response: {json.dumps(result, indent=4)}")
                        result_obj.outputs = result['message']

                    # if success, result['data']['outputs'] is the dict output of the end workflow node
                    elif result['data']['status'] == 'succeeded':
                        result_obj.data = result['data']
                        result_obj.outputs = result['data']['outputs']

                    # if failed, result['data']['outputs'] is None, return the error message in result['data']['error']
                    elif result['data']['status'] == 'failed':
                        # forward the status code only, do not parse the error message, it has been used already.
                        # - Node LLM run failed: [azure_openai] Rate Limit Error, Error code: 429 - {'error': {'code': '429', 'message': 'Requests to the ChatCompletions_Create Operation under Azure OpenAI API version 2024-02-01 have exceeded token rate limit of your current OpenAI S0 pricing tier. Please retry after 60 seconds. Please go here: https://aka.ms/oai/quotaincrease if you would like to further increase the default rate limit.'}}
                        m = cls.reg_status_code_galilei.search(result['data']['error'])
                        if m:
                            result_obj.status_code = int(m.group(1))
                        elif result_obj.status_code == 200:
                            result_obj.status_code = 500
                        result_obj.outputs = result['data']['error']
                        logger.warning(f"Response status code: {result_obj.status_code}")
                        logger.debug(f"Galilei failed payload: {json.dumps(payload, indent=4)}")
                        logger.warning(f"Galilei failed response: {json.dumps(result, indent=4)}")

                    else:
                        raise ValueError(f"Unhandled Galilei response.")

        return result_obj

