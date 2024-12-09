# -*- coding: utf-8 -*-

##########################################################################
# OpenLP - Open Source Lyrics Projection                                 #
# ---------------------------------------------------------------------- #
# Copyright (c) 2008-2024 OpenLP Developers                              #
# ---------------------------------------------------------------------- #
# This program is free software: you can redistribute it and/or modify   #
# it under the terms of the GNU General Public License as published by   #
# the Free Software Foundation, either version 3 of the License, or      #
# (at your option) any later version.                                    #
#                                                                        #
# This program is distributed in the hope that it will be useful,        #
# but WITHOUT ANY WARRANTY; without even the implied warranty of         #
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the          #
# GNU General Public License for more details.                           #
#                                                                        #
# You should have received a copy of the GNU General Public License      #
# along with this program.  If not, see <https://www.gnu.org/licenses/>. #
##########################################################################
"""
Provide Registry Services
"""
import logging
from typing import Any, Callable, Optional, List
from warnings import warn

from openlp.core.common import Singleton, de_hump, trace_error_handler
from tabulate import tabulate

from openlp.core.common.regmeta import RegistryMetadata, RegObjectType

log = logging.getLogger(__name__)


class Registry(metaclass=Singleton):
    """
    This is the Component Registry. It is a singleton object and is used to provide a lookup service for common
    objects with optional metadata.
    """
    log.info('Registry loaded')

    # Try to get around the AttributeError in tests
    functions_list = {}  # TODO: is that still needed as of the latest builds

    @classmethod
    def create(cls) -> 'Registry':
        """
        The constructor for the component registry providing a single registry of objects.
        """
        log.info('Registry Initialising')
        registry = cls()
        registry.service_list = {}
        registry.functions_list = {}
        registry.working_flags = {}
        registry._is_suppressing = False
        registry.metadata_list: dict[str, RegistryMetadata] = {}  # Unified list for all metadata
        return registry

    def toggle_suppressing(self) -> None:
        """
        Switch error message suppression during initialisation
        """
        self._is_suppressing = not self._is_suppressing

    def get(self, key: str) -> Any | None:
        """
        Extracts the registry value from the list based on the key passed in

        :param key: The service to be retrieved.
        """
        if key in self.service_list:
            return self.service_list[key]
        elif self._is_suppressing:
            return None
        else:
            warn(f'Service "{key}" not found in list', stacklevel=2)
            return None

    def register(self, key: str, reference: Any, metadata: Optional[RegistryMetadata] = None):
        """
        Registers a component against a key and stores metadata if provided.

        :param key: The unique key for the service - usually a major class like "renderer" or "main_window".
        :param reference: The service instance to register.
        :param metadata: Optional metadata about the service.
        """
        log.debug(f"Registering object {key}")
        if key in self.service_list:
            trace_error_handler(log)
            log.error(f"Duplicate service exception {key}")
            raise KeyError(f"Duplicate service exception {key}")

        # Register the reference
        self.service_list[key] = reference

        # Ensure metadata is initialized or create an empty instance
        metadata = metadata or RegistryMetadata(
            key=key,
            name="",
            type=None,
            location="",
        )

        # Populate missing fields
        if not metadata.key:
            metadata.key = key
        if not metadata.name:
            metadata.name = key
        if not metadata.type:
            metadata.type = RegObjectType.SERVICE
        if not metadata.location:
            # Use a fallback location if reference has no __module__ attribute
            metadata.location = getattr(reference, "__module__", "unknown")
        if not metadata.description:
            metadata.description = f"A registered service with key '{key}'."

        # Store the metadata
        self.metadata_list[key] = metadata

    def remove(self, key: str):
        """
        Removes the registry value and metadata based on the key from the relevant lists.

        :param key: The service to be deleted.
        """
        if key in self.service_list:
            del self.service_list[key]
        if key in self.metadata_list:
            del self.metadata_list[key]

    def register_function(self, event: str, function: Callable, metadata: Optional[RegistryMetadata] = None):
        """
        Register an event and associated function when the event is detected, i.e., event callback function.

        :param event: The event label to which one or more functions like "live_display_hide" need to respond.
            Number of places in the code base will/may need to respond to a single action event.
            This is dynamic loose coupling/interfacing, where the caller is not aware of the recipients.
        :param function: The function to call when the event occurs.
        :param metadata: Optional metadata about the function.
        """
        log.debug(f"Registering event {event}")
        if event in self.functions_list:
            self.functions_list[event].append(function)
        else:
            self.functions_list[event] = [function]

        # Ensure metadata is initialized or create an empty instance
        metadata = metadata or RegistryMetadata(
            key=event,
            name="",
            type=None,
            location="",
        )

        # Populate missing fields
        if not metadata.key:
            metadata.key = event
        if not metadata.name:
            metadata.name = function.__name__
        if not metadata.type:
            metadata.type = RegObjectType.FUNCTION
        if not metadata.location:
            metadata.location = function.__module__
        if not metadata.description:
            metadata.description = f"Handler for event '{event}'."

        # Store the metadata
        self.metadata_list[event] = metadata

    def remove_function(self, event: str, function: Callable):
        """
        Remove an event and associated handler

        :param event: The function description..
        :param function: The function to be removed from the event.
        """
        if event in self.functions_list and function in self.functions_list[event]:
            self.functions_list[event].remove(function)

    def has_function(self, event: str) -> bool:
        """
        Returns whether there's any handler associated with the event.

        :param event: The function to be checked
        """
        return event in self.functions_list

    def has(self, service_name: str) -> bool:
        """
        Returns whether there's any service registered with the provided name.

        :param service_name: The service name to be checked
        """
        return service_name in self.service_list

    def execute(self, event: str, *args, **kwargs) -> Any | None:
        """
        Execute all the handlers associated with the event and return an array of results.

        :param event: The function to be processed.
        :param args: Parameters to be passed to the function.
        :param kwargs: Parameters to be passed to the function.
        """
        log.debug(f'Running function {event}')
        results = []
        if self.has_function(event):
            for function in self.functions_list[event]:
                try:
                    result = function(*args, **kwargs)
                    if result is not None:
                        results.append(result)
                except TypeError:
                    trace_error_handler(log)
                    log.exception('Exception for function {function}'.format(function=function))  # TODO: simplify?
        else:
            if log.getEffectiveLevel() == logging.DEBUG:
                trace_error_handler(log)
                log.error('Event {event} called but not registered'.format(event=event))  # TODO: simplify?
        return results

    def get_flag(self, key: str) -> Any | None:
        """
        Extracts the working_flag value from the list based on the key passed in.

        :param key: The flag to be retrieved.
        """
        if key in self.working_flags:
            return self.working_flags[key]
        elif self._is_suppressing:
            return None
        else:
            trace_error_handler(log)
            log.error('Working Flag {key} not found in list'.format(key=key))  # TODO: simplify?
            raise KeyError('Working Flag {key} not found in list'.format(key=key))  # TODO: simplify?

    def set_flag(self, key: str, reference: Any, metadata: Optional[RegistryMetadata] = None):
        """
        Sets a working flag and registers metadata if provided.

        :param key: The unique key for the working flag.
        :param reference: The data to associate with the flag.
        :param metadata: Optional metadata about the flag.
        """
        log.debug(f"Setting flag {key}")

        # Register the flag
        self.working_flags[key] = reference

        # Ensure metadata is initialized or create an empty instance
        metadata = metadata or RegistryMetadata(
            key=key,
            name="",
            type=None,
            location="",
        )

        # Populate missing fields
        if not metadata.key:
            metadata.key = key
        if not metadata.name:
            metadata.name = f"Flag: {key}"
        if not metadata.type:
            metadata.type = RegObjectType.FLAG
        if not metadata.location:
            metadata.location = "registry.working_flags"
        if not metadata.description:
            metadata.description = f"Flag value for '{key}'."
        if metadata.custom_fields is None:
            metadata.custom_fields = {}
        metadata.custom_fields["value"] = reference

        # Store the metadata
        self.metadata_list[key] = metadata

    def remove_flag(self, key: str):
        """
        Removes the working flags value from the list based on the key passed.

        :param key: The working_flag to be deleted.
        """
        if key in self.working_flags:
            del self.working_flags[key]

    def set_metadata(self, key: str, metadata: RegistryMetadata):
        """
        Sets metadata for a specific key in the metadata list.

        :param key: The key for which metadata is being set.
        :param metadata: The metadata instance to associate with the key.
        """
        if not isinstance(metadata, RegistryMetadata):
            raise TypeError("The metadata must be an instance of RegistryMetadata.")
        log.debug(f"Setting metadata for key {key}")
        self.metadata_list[key] = metadata

    def get_metadata(self, key: str) -> Optional[RegistryMetadata]:
        """
        Retrieves metadata for a specific key.

        :param key: The key to retrieve metadata for.
        :return: The metadata associated with the key, or None if not found.
        """
        log.debug(f"Retrieving metadata for key {key}")
        return self.metadata_list.get(key)

    def print_registry_basic(self):
        """
        Print all registered services, functions, and flags in the Registry, formatted as tables.
        """
        print("\n=== Registry Contents ===")

        # Format services as a table
        print("\n--- Registered Services (Key-Value Pairs) ---")
        if self.service_list:
            services_table = [
                [key, type(reference).__name__, reference.__class__.__module__]
                for key, reference in self.service_list.items()
            ]
            print(tabulate(services_table, headers=["Key", "Type", "Module"], tablefmt="grid"))
        else:
            print("No registered services.")

        # Format functions as a table with grouped entries
        print("\n--- Registered Functions (Key-Function Pairs) ---")
        if self.functions_list:
            # Grouping functions by event
            grouped_table = []
            for event, functions in self.functions_list.items():
                # Combine all function names and module names into multiline strings
                function_lines = "\n".join(func.__name__ for func in functions)
                module_lines = "\n".join(func.__module__ for func in functions)
                grouped_table.append([event, function_lines, module_lines])
            print(tabulate(grouped_table, headers=["Event", "Function(s)", "Module(s)"], tablefmt="grid",
                           stralign="left"))
        else:
            print("No registered functions.")

        # Format flags as a table
        print("\n--- Working Flags (Key-Value Pairs) ---")
        if self.working_flags:
            flags_table = [
                [key, type(value).__name__, value] for key, value in self.working_flags.items()
            ]
            print(tabulate(flags_table, headers=["Key", "Type", "Value"], tablefmt="grid"))
        else:
            print("No working flags.")

        print("\n=== End of Registry Contents ===\n")

    def print_registry_metadata(
            self, keys: Optional[List[str]] = None, sort_by: Optional[str] = None
    ):
        """
        Print metadata for specific keys or all keys if None. Optionally sort the table.

        :param keys: List of keys to filter metadata. If None, include all keys.
        :param sort_by: Column name to sort the table by (e.g., "Name", "Type").
        """
        print("\n=== Registry Metadata ===")

        # Filter metadata if keys are provided
        filtered_metadata = (
            {key: self.metadata_list[key] for key in keys if key in self.metadata_list}
            if keys
            else self.metadata_list
        )

        if not filtered_metadata:
            print("No metadata available.")
            return

        # Convert metadata to a list of tuples for sorting
        metadata_items = list(filtered_metadata.items())

        # Sort the metadata items if a sort column is specified
        if sort_by:
            column_index = {
                "Key": 0,
                "Name": 1,
                "Type": 2,
                "Location": 3,
                "Description": 4,
            }.get(sort_by, 0)  # Default to "Key" if column not found

            # Create a helper function to extract the appropriate field for sorting
            def sort_key(item):
                metadata = item[1]
                fields = [
                    item[0],  # Key
                    metadata.name,
                    metadata.type.value if metadata.type else "N/A",
                    metadata.location,
                    metadata.description or "N/A",
                ]
                return str(fields[column_index]).lower()  # Case-insensitive sorting

            metadata_items = sorted(metadata_items, key=sort_key)

        # Create the metadata table with indices
        metadata_table = [
            [
                idx + 1,
                key,
                metadata.name,
                metadata.type.value if metadata.type else "N/A",
                metadata.location,
                metadata.description or "N/A",
            ]
            for idx, (key, metadata) in enumerate(metadata_items)
        ]

        # Print the table
        print(
            tabulate(
                metadata_table,
                headers=["Index", "Key", "Name", "Type", "Location", "Description"],
                tablefmt="grid",
                stralign="left",
            )
        )

        print("\n=== End of Registry Metadata ===")


class RegistryBase:
    """
    Base class for registering components and lifecycle hooks at runtime.
    """

    def __init__(self, *args, **kwargs):
        """
        Register the class and its lifecycle event hooks for bootstrapping.
        """

        try:
            super().__init__(*args, **kwargs)
        except TypeError:
            super().__init__()

        # Get metadata defined by the child class or use the default
        base_metadata = self.define_metadata()

        if not isinstance(base_metadata, RegistryMetadata):
            raise TypeError("The define_metadata method must return an instance of RegistryMetadata.")

        # Register the service/component using the base metadata
        Registry().register(base_metadata.key, self, base_metadata)

        # Register lifecycle hooks dynamically, building on the base metadata
        self._register_event("bootstrap_initialise", self.bootstrap_initialise, base_metadata)
        self._register_event("bootstrap_post_set_up", self.bootstrap_post_set_up, base_metadata)
        self._register_event("bootstrap_completion", self.bootstrap_completion, base_metadata)

    def define_metadata(self) -> RegistryMetadata:
        """
        Define and return metadata for the component.
        This method can be overridden by derived classes to customize metadata.

        :return: A RegistryMetadata instance.
        """
        return RegistryMetadata(
            key=de_hump(self.__class__.__name__),
            name=self.__class__.__name__,
            type=RegObjectType.COMPONENT,  # Default to "component"
            location=self.__class__.__module__,
            description=f"A registered instance of {self.__class__.__name__}.",
        )

    def _register_event(self, event_name: str, handler: Callable, base_metadata: RegistryMetadata):
        """
        Register an event callback by extending the base metadata.

        :param event_name: The name of the event to register (e.g., "bootstrap_initialise").
        :param handler: The function to be registered as the event callback.
        :param base_metadata: The base metadata for the component.
        """
        # Build on the base metadata to create event-specific metadata
        event_metadata = RegistryMetadata(
            key=f"{base_metadata.key}_{event_name}",
            name=f"{base_metadata.name} - {event_name.replace('_', ' ').title()}",
            type=RegObjectType.FUNCTION,  # Mark event callbacks as functions
            location=base_metadata.location,
            description=f"{event_name.replace('_', ' ').title()} handler for {base_metadata.name}.",
            parent=base_metadata.key,  # Link event metadata to the component
            dependencies=base_metadata.dependencies,
            custom_fields={**(base_metadata.custom_fields or {}), "event_name": event_name},
        )
        Registry().register_function(event_name, handler, event_metadata)

    def bootstrap_initialise(self):
        """
        Placeholder method to be overridden by subclasses.
        """
        pass

    def bootstrap_post_set_up(self):
        """
        Placeholder method to be overridden by subclasses.
        """
        pass

    def bootstrap_completion(self):
        """
        Placeholder method to be overridden by subclasses.
        """
        pass
