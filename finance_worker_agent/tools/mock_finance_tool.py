from platform_core.tools.tool import Tool

class MockFinanceTool(Tool):
     NAME = "mock_finance_tool"
     def __init__(self):
        super().__init__(
                 MockFinanceTool.NAME,
                 "Mock finance tool for testing purposes.",
                 [
                      {
                           "name": "do_nothing",
                           "description": "do nothing function."
                      }
                 ]
                 )
            
    
     @classmethod
     def create(cls, _worker):
             return cls()
    
     def do_nothing(self):
              return "I told you I do NOTHING!"
               