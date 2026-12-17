from platform_core.agents.worker_agent import WorkerAgent
from platform_core.providers.provider import Provider
from finance_worker_agent.bill import Bill
from platform_core.models.message import Message, MessageRole
from platform_core.models.personality_spec import PersonalitySpec
from platform_core.models.chat_session import ChatSession
from platform_core.prompts.prompt_builder import PromptBuilder
from finance_worker_agent.bills import Bills
from platform_core.tools.tool import Tool
from dataclasses import asdict
from platform_core.tools.tool_discovery import ToolDiscovery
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
        personality: PersonalitySpec,
        worker_id: str,
        provider: Provider,
        changed_definition_callback=None,
    ):
        super().__init__(
            name=name,
            personality=personality,
            worker_id=worker_id,
            provider=provider,
            changed_definition_callback=changed_definition_callback,
        )
        self.bills = Bills()
        self.bills.load()
        self.load_tools()
        self.debug = False

    def use_tool(self, tool_name, func_name):
        return self.tool_box.execute({"tool": tool_name, "function": func_name})

    def add_bill(self, bill):
        self.bills.add_bill(bill)

    def get_bill(self, name):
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
        bill_lines = ""
        for bill in self.list_bills():
            bill_lines += (
                f" - {bill['name']}: ${bill['amount']:.2f} {bill['due_date']}\n"
            )

        MOCK_BILL_SUMMARY = f"""
                  Bill Summary
           
                  You currently have {self.bills.bills_count} bills.
           
                  Total obligations: ${total:.2f}
           
                  Bills:
                  {bill_lines}
                  """
        return MOCK_BILL_SUMMARY

    def get_largest_bill(self):
        return self.bills.get_largest_bill()

    def get_smallest_bill(self):
        return self.bills.get_smallest_bill()

    # def debug_print(self, *args):
    #     if self.debug:
    #         print(*args)
