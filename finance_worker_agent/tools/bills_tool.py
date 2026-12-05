from finance_worker_agent.bills import Bills
from platform_core.tools.tool import Tool

class BillsTool(Tool):
    NAME = "bills_tool"
    def  __init__(
        self,
        bills: Bills
    ):
        super().__init__(
             BillsTool.NAME,
             "Provides access to bill information.",
             [
                  {
                       "name": "list_bills",
                       "description": "Returns all registered bills."
                  }
             ]
             )
        
        self.bills = bills

    @classmethod
    def create(cls, worker):
         return cls(worker.bills)

    def list_bills(self):
          return self.bills.to_dict_list()
           