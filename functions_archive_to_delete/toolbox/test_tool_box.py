
from finance_worker import FinanceWorker
from finance_worker_agent.tools.bills_tool import BillsTool
from finance_worker_agent.tools.mock_finance_tool import MockFinanceTool
from finance_worker_agent.bills import Bills
from finance_worker_agent.bill import Bill
from platform_core.kernel.kernel import Kernel
from platform_core.tools.tool_discovery import ToolDiscovery
from platform_core.models.provider_spec import ProviderSpec, ProviderType
from platform_core.factories.worker_agent_factory import WorkerAgentFactory
from platform_core.providers.openai_provider import OpenAIProvider
from platform_core.models.worker_spec import WorkerSpec
from platform_core.tools.tool_box import ToolBox
from datetime import date
import pytest
# import tools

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

"""
,
        worker_type = "finance",
        worker_class = FinanceWorker
                              )
     finance_agent = factory.create_worker_agent(worker_spec)
    
     # bill_1 = Bill(
     #                 "Electric Bill",
     #                 165.00,
     #                 date(2026, 11, 14)
     #         )
    
     # bill_2 = Bill(
     #                 "Mowing",
     #                 155.0,
     #                 date(2026, 11, 14)
     #         )
     # bill_3 = Bill(
     #                 "Phones",
     #                 96.0,
     #                 date(2026, 11, 4)
     #         )
     # bills = Bills()
     # bills.add_bill(bill_1)
     # bills.add_bill(bill_2)
     # bills.add_bill(bill_3)
     # bills.save()

     # finance_agent.bills = bills
     return finance_agent

def add_bills_tool_capability(worker):
       bills = worker.bills
       tool = BillsTool(bills)
       worker.tool_box.add(tool)
       return worker

def test_can_add_tool():
    tool_box = ToolBox()
    bills = Bills()
    bills_tool = BillsTool(bills)

    assert not tool_box.has_tool(bills_tool.name)
    tool_box.add(bills_tool)
    assert tool_box.has_tool(bills_tool.name)

def test_can_get_tool():
    tool_box = ToolBox()
    bills = Bills()
    bills_tool = BillsTool(bills)
    tool_box.add(bills_tool)

    tool = tool_box.get_tool(bills_tool.name)

    assert tool is bills_tool


def test_execute_calls_tool_function():
    tool_box = ToolBox()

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

    bills_tool = BillsTool(bills)
    tool_box.add(bills_tool)
    tool_request = {
                             "tool": "bills_tool",
                             "function": "list_bills"
                      }
    result = tool_box.execute(tool_request)
    assert result is not None
    assert len(result) == 3
    bill_names = [bill["name"] for bill in result]

    assert len(result) == 3
    assert "Electric Bill" in bill_names
    assert "Mowing" in bill_names
    assert "Phones" in bill_names
                

def test_execute_raises_error_for_unkown_tool():
    tool_box = ToolBox()
    with pytest.raises(ValueError):
        tool_box.execute(
        {"tool": "account_tool",
         "function": "list_accounts"}
    )

def test_bills_tool_can_create_self():
     worker = setup_test()
     tool = BillsTool.create(worker)

     assert isinstance(tool, BillsTool)
     assert tool.bills.bills_count == 3

def test_finance_worker_loads_available_tools():
     worker = setup_test()
     assert worker.tool_box.has_tool(BillsTool.NAME)

def  test_finance_worker_loads_multiple_tools():
     worker = setup_test()
     assert worker.tool_box.has_tool(BillsTool.NAME)
     assert worker.tool_box.has_tool(MockFinanceTool.NAME)

def test_discovered_tool_can_be_executed():
     worker = setup_test()

     result = worker.tool_box.execute(
         {
             "tool": MockFinanceTool.NAME,
             "function": "do_nothing"
         }
     )

     assert result == "I told you I do NOTHING!"

def test_all_discovered_tools_are_registered():
          # worker = add_bills_tool_capability(setup_test())
          worker = setup_test()
          discovered_tools = []
          assert len(discovered_tools) == 0
          discovered_tools = ToolDiscovery.discover(worker)
          assert len(discovered_tools) > 0
          for tool in discovered_tools:
               assert worker.tool_box.has_tool(tool.NAME)

    
  
