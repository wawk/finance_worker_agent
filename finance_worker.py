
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
from platform_core.tools.tool_discovery  import ToolDiscovery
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
            changed_definition_callback=None
            ):
                super().__init__(
                        name = name,
                        personality = personality, 
                        worker_id = worker_id,
                        provider = provider,
                        changed_definition_callback=changed_definition_callback
                        )
                self.bills = Bills()
                self.bills.load()
                self.load_tools()
              

    def use_tool(self, tool_name, func_name):
           return self.tool_box.execute(
                  {
                         "tool": tool_name,
                         "function": func_name
                  }
           )

    def answer(self, question):

    # Add the user's message to the conversation
       self.session.add_message(
              Message(
                     MessageRole.USER,
                     question
              )
       )

       print(self.session.messages_count)

       understanding = self.understand(question)

       # Simple conversation path
       if not understanding["required_tools"]:

              response = self.process(self.session)

              self.session.add_message(
              Message(
                     MessageRole.ASSISTANT,
                     response
              )
              )

              print(self.session.messages_count)

              return response

       # -------------------------
       # Tool selection
       # -------------------------

       instructions = PromptBuilder().build_tool_selection_prompt(
              question,
               self.tool_box
       )

       tool_session = ChatSession()

       tool_session.add_message(
               Message(
              MessageRole.SYSTEM,
               instructions
              )
       )

       tool_session.add_message(
               Message(
               MessageRole.USER,
              question
              )
       )

       tool_request = json.loads(
              self.process(tool_session)
       )

       tool_result = self.tool_box.execute(
               tool_request
       )

        # -------------------------
       # Build final response
       # -------------------------

       response_session = ChatSession()

       response_session.add_message(
              Message(
                     MessageRole.SYSTEM,
            """
            Answer the user's question using the supplied tool results.
            """
              )
       )

       response_session.add_message(
              Message(
              MessageRole.USER,
              f"""
              User Question:
              {question}

               Tool Result:
              {tool_result}
              """
              )
       )

       response = self.process(
              response_session
       )

       self.session.add_message(
              Message(
              MessageRole.ASSISTANT,
              response
              )
       )

       return response

#     def answer(self, question):

#     # Add the user's message to the conversation
#        self.session.add_message(
#               Message(
#               MessageRole.USER,
#               question
#               )
#     )

#        print(self.session.messages_count)

#        understanding = self.understand(question)

#        if not understanding["required_tools"]:

#               response = self.process(self.session)

#               self.session.add_message(
#                Message(
#                      MessageRole.ASSISTANT,
#                      response
#               )
#               )

#               print(self.session.messages_count)

#               return response

#        prompt = PromptBuilder().build_tool_selection_prompt(
#               question,
#               self.tool_box
#        )

#        tool_request = json.loads(
#               self.process(prompt)
#        )

#        tool_result = self.tool_box.execute(
#               tool_request
#        )

#        response = self.process(
#               f"""
#         User Question:
#         {question}

#         Tool Result:
#         {tool_result}

#         Answer the question.
#         """
#        )

#        self.session.add_message(
#               Message(
#               MessageRole.ASSISTANT,
#               response
#               )
#     )

#        return response
           
#     def answer(self, question):
#            self.session.add_message(
#                   Message(
#                          MessageRole.USER,
#                          question
#                   )
#            )
#            print(self.session.messages_count)
#            understanding = self.understand(question)
#            if not understanding["required_tools"]:
#               # response = self.process(question)
#               # prompt = self.build_prompt(question)

#               response = self.process(prompt)
#               self.session.add_message(
#                      Message(
#                             MessageRole.ASSISTANT,
#                             response
#                      )
#               )
#               print(self.session.messages_count)

#               # print("DIRECT RESPONSE:")
#               # print(repr(response))

#               return response
#        #     if not understanding["required_tools"]:
#        #            return self.process(question)
#            prompt = PromptBuilder().build_tool_selection_prompt(
#                   question,
#                   self.tool_box
#            )
                         
#            tool_request = json.loads(self.process(prompt))
#            tool_result = self.tool_box.execute(tool_request)
           
           
#            return self.process(
#                             f"""
#                                    User Question: 
#                                    {question}
#                                    Tool Result: 
#                                    {tool_result}
#                                    Answer the question.
#                                    """
#                    ) 
           
                  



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
                    f" - {bill["name"]}: "
                    f"${bill["amount"]:.2f} "
                    f"{bill["due_date"]}\n"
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
           


             
              
           
