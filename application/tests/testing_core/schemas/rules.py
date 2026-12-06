from enum import Enum

from api.service.rules.numerate_dict import numerate_dict
from pydantic import BaseModel, ConfigDict, model_validator


class RULES_ENUM(Enum):
    RULES_1 = {
        "запрещена реклама": "ban",
        "запрещен спам": "mute",
        "запрещены оскорбления": "жick",
        "запрещена скрытая реклама": "ban",
        "запрещена реклама профиля": "ban",
        "запрещена реклама 18+ и не легальных ресурсов": "ban",
        "запрещена реклама игорных сервисов": "ban",
    }

    RULES_NUMBERED_1 = numerate_dict(RULES_1)

    RULES_2 = {"bad thing": "action"}

    RULES_NUMBERED_2 = numerate_dict(RULES_2)


class RulesModel(BaseModel):
    rules: dict[str, str] = RULES_ENUM.RULES_1.value
    rules_numbered: dict[str, dict[str, str]] = RULES_ENUM.RULES_NUMBERED_1.value

    rules2: dict[str, str] = RULES_ENUM.RULES_2.value
    rules_numbered2: dict[str, dict[str, str]] = RULES_ENUM.RULES_NUMBERED_2.value


class RulesValidationSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rules: dict[str, str]
    rules_numbered: dict[str, dict[str, str]]

    @model_validator(mode="before")
    @classmethod
    def validate_dicts(cls, data):
        if isinstance(data, dict):
            data: dict
            rules = data.get("rules")
            rules_numbered = data.get("rules_numbered")

            if rules != RULES_ENUM.RULES_1.value:
                if rules != RULES_ENUM.RULES_2.value:
                    raise ValueError(f"Input rules is not compare installed rules [input={rules}]")
            if rules_numbered != RULES_ENUM.RULES_NUMBERED_1.value:
                if rules_numbered != RULES_ENUM.RULES_NUMBERED_2.value:
                    raise ValueError(f"Input numbered rules is not compare installed numbered rules [input={rules_numbered}]")

            return data

        raise ValueError("Input data should be a dicatonary type")
