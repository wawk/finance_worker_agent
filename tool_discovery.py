import pkgutil
import importlib
import inspect
from tools.tool import Tool

class ToolDiscovery:
    @staticmethod
    def discover(worker):
        discovered_tools = []
        for module_info in pkgutil.iter_modules(
                      worker.TOOLS_PACKAGE.__path__
               ):
                      module = importlib.import_module(
                             f"{worker.TOOLS_PACKAGE.__name__}.{module_info.name}"
        
                      )
                      for _, cls in inspect.getmembers(
                             module,
                             inspect.isclass
                      ):
                             if not issubclass(cls, Tool):
                                    continue
        
                             if cls is Tool:
                                    continue
        
                             if not hasattr(cls, "create"):
                                    continue
        
                             tool = cls.create(worker)
                             discovered_tools.append(tool)
        return discovered_tools
                      