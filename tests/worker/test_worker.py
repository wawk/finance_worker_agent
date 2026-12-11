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
from platform_core.prompts.prompt_builder import PromptBuilder
from platform_core.models.personality_spec import PersonalitySpec
from datetime import date
from dataclasses import asdict
import os
import json

def setup_test ( personality = None):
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
                                  personality,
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
       worker.tool_box.add(tool)
       return worker


def test_finance_worker_can_answer_questions_about_bills():

    finance_worker = setup_test()
    response = finance_worker.process("What bills fo I have?")

    assert response is not None

# def test_finance_worker_uses_bill_context():

#      finance_worker = setup_test()
#      response = finance_worker.process("What bills fo I have?")
#      assert "Electric Bill" in response


def test_tool_box_executes_list_bills():
    finance_worker = setup_test()

    tool = BillsTool(finance_worker.bills)
    finance_worker.tool_box.add(tool)

    bills_list = finance_worker.tool_box.execute(
        {
            "tool": "bills_tool",
            "function": "list_bills"
        }
    )


    assert len(bills_list) == 3
    assert any(
        "Electric Bill" in line["name"]
        for line in bills_list
    )

      
def test_finance_worker_can_find_registered_bills_tool():
            finance_worker = add_bills_tool_capability(setup_test())
            tool = finance_worker.tool_box.tools.get("bills_tool")
            assert tool is not None
            assert isinstance(tool, BillsTool)

def test_finance_worker_can_use_bills_tool():
            finance_worker = add_bills_tool_capability(setup_test())
            bills_list = finance_worker.use_tool(BillsTool.NAME, "list_bills")
            assert len(bills_list) == 3
              

def test_answer():
        finance_worker = add_bills_tool_capability(setup_test())
        
        question = "When is my Electric Bill due?"
        final_response = finance_worker.answer(question)
        
        print(final_response)

def test_personality_spec_in_worker():
       rachel = PersonalitySpec(
              name="Rachel",
              description =  """
              You are warm, encouraging , patient, supportive and friendly female.
              You enoy teaching while helping.
              You explain thing clearly with a quirky wit.
            """
       )
       worker = setup_test(rachel)
       question = "who are you"
       response = worker.answer(question)

       print(response)
