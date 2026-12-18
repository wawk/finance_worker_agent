from finance_worker_agent.bills import Bills
from finance_worker_agent.bill import Bill
from platform_core.tools.tool import Tool
from finance_worker_agent.bill import Field
from datetime import date


class BillsTool(Tool):
    NAME = "bills_tool"

    def __init__(self, bills: Bills):
        super().__init__(
            BillsTool.NAME,
            "Provides access to bill information.",
            [
                {"name": "list_bills", "description": "Returns all registered bills."},
                {
                    "name": "add_bill",
                    "description": "Adds a new bill to bill registry.",
                },
                {
                    "name": "update_bill",
                    "description": (
                        "Updates the due date of an existing bill. "
                        "Use this function when the user asks to correct "
                        "or change a bill's due date. "
                        "Requires name and due_date arguments. "
                        "due_date must use YYYY-MM-DD format."
                    ),
                },
                {
                    "name": "remove_bill",
                    "description": (
                        "Removes an existing bill from the bill registry."
                        "Use this when a user asks to remove a bill."
                    ),
                },
            ],
        )

        self.bills = bills

    @classmethod
    def create(cls, worker):
        return cls(worker.bills)

    def list_bills(self):
        return self.bills.to_dict_list()

    def add_bill(self, name: str, amount: float, due_date: str):
        arguments_dict = {"name": name, "amount": amount, "due_date": due_date}
        bill = Bill.from_dict(arguments_dict)
        self.bills.add_bill(bill)
        return self.bills.has_bill(name)

    def update_bill(self, name: str, due_date: str):
        converted_date = date.fromisoformat(due_date)
        updated_bill = self.bills.update(name, Field.DUE_DATE, converted_date)
        return updated_bill is not None

    def remove_bill(self, name: str):
        self.bills.remove_bill(name)
        return not self.bills.has_bill(name)
