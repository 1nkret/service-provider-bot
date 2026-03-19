import os

import yaml

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "survey.yaml")


def load_survey_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_services(config: dict) -> list[dict]:
    return config.get("services", [])


def get_service_by_key(config: dict, key: str) -> dict | None:
    for svc in get_services(config):
        if svc["key"] == key:
            return svc
    return None


def get_steps(service: dict) -> list[dict]:
    return service.get("steps", [])
