from enum import Enum
from typing import List, Optional, Any

class RegObjectType(Enum):
    """
    Enum to strictly define the types of registry objects.
    """
    SERVICE = "service"
    FUNCTION = "function"
    EVENT_CALLBACK = "event_callback"
    FLAG = "flag"
    PLUGIN = "plugin"
    MODULE = "module"
    COMPONENT = "component"
    TASK = "task"
    ACTION = "action"

class RegistryMetadata:
    """
    A class representing metadata for objects in the registry.

    Attributes:
        key (str): The unique key used to retrieve the object.
        name (str): The name of the object.
        type (RegObjectType): The type or category of the object (e.g., 'service', 'plugin').
        location (str): The module or location of the object.
        parent (str): The parent object or module, if applicable.
        dependencies (Optional[List[str]]): A list of dependencies required by the object.
        concurrency (Optional[bool]): Whether the object supports concurrent access.
        plugin (Optional[bool]): Indicates if the object is part of a plugin system.
        api_endpoint (Optional[str]): The associated API endpoint, if applicable.
        description (Optional[str]): A textual explanation of the object.
        custom_fields (Optional[Any]): A flexible dictionary for user-defined metadata.
    """

    def __init__(
        self,
        key: str,
        name: str,
        type: RegObjectType,
        location: str = "",
        parent: str = "",
        dependencies: Optional[List[str]] = None,
        concurrency: Optional[bool] = None,
        plugin: Optional[bool] = None,
        api_endpoint: Optional[str] = None,
        description: Optional[str] = None,
        custom_fields: Optional[Any] = None,
    ):
        self.key = key
        self.name = name
        self.type = type
        self.location = location
        self.parent = parent
        self.dependencies = dependencies
        self.concurrency = concurrency
        self.plugin = plugin
        self.api_endpoint = api_endpoint
        self.description = description
        self.custom_fields = custom_fields

    def __repr__(self) -> str:
        """
        Returns a string representation of the metadata object.
        """
        return (
            f"RegistryMetadata(key={self.key}, name={self.name}, type={self.type}, "
            f"location={self.location}, parent={self.parent}, dependencies={self.dependencies}, "
            f"concurrency={self.concurrency}, plugin={self.plugin}, api_endpoint={self.api_endpoint}, "
            f"description={self.description}, custom_fields={self.custom_fields})"
        )


## Example metadata registration

# metadata = RegistryMetadata(
#     key="example_key",
#     name="Example Function",
#     type=RegObjectType.FUNCTION,
#     location="functions.example",
#     parent="module_name",
#     dependencies=["dependency1", "dependency2"],
#     concurrency=True,
#     plugin=False,
#     api_endpoint="/example",
#     description="This is an example function object.",
#     custom_fields={"extra_info": "Some additional metadata"}
# )

