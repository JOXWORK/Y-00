from enum import Enum


class PytestMessages(str, Enum):
    RULES_NOT_FOUND = "Rules not found"
    RULES_WAS_NOT_DELETED = "Rules was not deleted"
