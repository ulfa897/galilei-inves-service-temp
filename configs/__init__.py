import os
from pathlib import Path
from dynaconf import Dynaconf


class AppConfig(object):
    _obj: Dynaconf = None

    @classmethod
    def initiate(cls, reinitiate: bool = False):
        if cls._obj is None or reinitiate:
            cls._obj = Dynaconf(
                environments=True,
                root_path=os.path.join(os.getcwd(), 'configs'),
                settings_files=['*.toml', '*yaml', '*.json', '*.ini'],
                env_switcher='ENVIRONMENT',
                envvar_prefix='APP_CONFIG',
                load_dotenv=True,
                dotenv_path=(Path(os.getcwd()) / '.env').as_posix(),
                merge_enabled=True
            )

    @classmethod
    def get_config(cls) -> Dynaconf:
        cls.initiate()
        return cls._obj


app_config = AppConfig.get_config()
