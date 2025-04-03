import importlib.abc
import importlib.util
import sys

class OpenLPToContribFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        # Check if the module name starts with "openlp."
        if fullname.startswith("openlp."):
            # Remap to "contrib." instead
            new_name = "contrib." + fullname[len("openlp."):]
            # Use the normal finder to get the spec for the remapped module
            return importlib.util.find_spec(new_name)
        return None

# Insert our custom finder at the beginning of the meta path
sys.meta_path.insert(0, OpenLPToContribFinder())
