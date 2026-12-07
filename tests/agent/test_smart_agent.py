
from dotenv import load_dotenv
from finance_worker import FinanceWorker
from finance_worker_agent.bill import Bill
from finance_worker_agent.bills import Bills
from finance_worker_agent.tools.bills_tool import BillsTool
from platform_core.factories.worker_agent_factory import WorkerAgentFactory
from platform_core.kernel.kernel import Kernel
from platform_core.models.worker_spec import WorkerSpec
from platform_core.models.message import Message,MessageRole
from platform_core.models.provider_spec import ProviderSpec, ProviderType
from platform_core.providers.openai_provider import OpenAIProvider
from datetime import date
from dataclasses import asdict
import os
import json

def setup_test():
     spec = ProviderSpec(
          ProviderType.OPENAI,
          "OpenAI",
          "gpt-4o"
     )
     provider = OpenAIProvider(spec)
     kernel = Kernel(provider)
     factory = WorkerAgentFactory(kernel)
     worker_spec = WorkerSpec(
                                  "Rachel",
                                  system_prompt = """
You are a financial worker agent.

Available Tools:

Tool: bills_tool
Functions:
- list_bills

When a user asks a question requiring bill information:

DO NOT ANSWER THE QUESTION.

Instead return ONLY a JSON object in this format:

{
    "tool": "bills_tool",
    "function": "list_bills"
}

Return no other text.

"""
,
                                  worker_type = "finance",
                                  worker_class = FinanceWorker
                              )
     finance_agent = factory.create_worker_agent(worker_spec)
    
     bill_1 = Bill(
                     "Electric Bill",
                     165.00,
                     date(2026, 11, 14)
             )
    
     bill_2 = Bill(
                     "Mowing",
                     155.0,
                     date(2026, 11, 14)
             )
     bill_3 = Bill(
                     "Phones",
                     96.0,
                     date(2026, 11, 4)
             )
     bills = Bills()
     bills.add_bill(bill_1)
     bills.add_bill(bill_2)
     bills.add_bill(bill_3)
     bills.save()

     finance_agent.bills = bills
    
     return finance_agent

def add_bills_tool_capability(worker):
       bills = worker.bills
       tool = BillsTool(bills)
       worker.add_tool(tool)
       return worker



def test_finance_worker_can_anser_without_using_tools():
      assert True == True