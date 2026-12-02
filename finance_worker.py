
from agents.worker_agent import WorkerAgent
from providers.provider import Provider
from finance_worker_agent.bill import Bill
from prompts.prompt_builder import PromptBuilder
from finance_worker_agent.bills import Bills
from tools.tool import Tool
from dataclasses import asdict
from tool_discovery import ToolDiscovery
import os
import json
import pkgutil
import finance_worker_agent.tools
import importlib
import inspect



class FinanceWorker(WorkerAgent):
    TOOLS_PACKAGE = finance_worker_agent.tools
    def __init__(
            self, 
            name: str, 
            worker_id: str,
            provider: Provider,
            changed_definition_callback=None
            ):
                super().__init__(
                        name = name, 
                        worker_id = worker_id,
                        provider = provider,
                        changed_definition_callback=changed_definition_callback
                        )
                self.bills = Bills()
                self.bills.load()
                self.load_tools()

    def load_tools(self):
            for tool in ToolDiscovery().discover(self):
                   self.tool_box.add(tool)
           
       # for module_info in pkgutil.iter_modules(
       #        finance_worker_agent.tools.__path__
       # ):
       #        module = importlib.import_module(
       #               f"finance_worker_agent.tools.{module_info.name}"

       #        )
       #        for _, cls in inspect.getmembers(
       #               module,
       #               inspect.isclass
       #        ):
       #               if not issubclass(cls, Tool):
       #                      continue

       #               if cls is Tool:
       #                      continue

       #               if not hasattr(cls, "create"):
       #                      continue

       #               tool = cls.create(self)
       #               self.tool_box.add(tool)
              
              

    def use_tool(self, tool_name, func_name):
           return self.tool_box.execute(
                  {
                         "tool": tool_name,
                         "function": func_name
                  }
           )
           
    def answer(self, question):
           prompt = PromptBuilder().build_tool_selection_prompt(
                  question,
                  self.tool_box
           )
                         
           tool_request = json.loads(self.process(prompt))
           tool_result = self.tool_box.execute(tool_request)
           
           
           return self.process(
                            f"""
                                   User Question: 
                                   {question}
                                   Tool Result: 
                                   {tool_result}
                                   Answer the question.
                                   """
                   ) 
           
                  



    def add_bill(self,bill):
          self.bills.add_bill(bill)
            

    def get_bill(self,name):
            if name is None:
                return None
            if name.strip() == "":
                   return None
            if not self.bills.has_bill(name):
                   return None

            bill = self.bills.get_bill(name)
            return bill
                                  

    def list_bills(self):
          list = self.bills.list_bills()
          return list


    def save_bills(self):
          self.bills.save()
       

    def load_bills(self):
           self.bills.load()
      
    def remove_bill(self, bill_name):
             removed_bill = self.bills.remove_bill(bill_name)
             return removed_bill

  
    def get_bill_summary(self):
               # Temporary for testing purposes only
               total = self.bills.bills_total
               bill_lines =  ""
               for  bill in self.list_bills():
                  bill_lines += (
                    f" - {bill.name}: "
                    f"${bill.amount:.2f} "
                    f"{bill.due_date}\n"
                                  )
           
               MOCK_BILL_SUMMARY = f"""
                  Bill Summary
           
                  You currently have {self.bills.bills_count} bills.
           
                  Total obligations: ${total:.2f}
           
                  Bills:
                  {bill_lines}
                  """
               return  MOCK_BILL_SUMMARY

    def get_largest_bill(self):
            return self.bills.get_largest_bill()

    def get_smallest_bill(self):
           return self.bills.get_smallest_bill()
           


             
              
           
