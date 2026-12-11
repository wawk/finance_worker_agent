
from finance_worker  import FinanceWorker
from platform_core.models.provider_spec import ProviderSpec, ProviderType
from platform_core.models.worker_spec import WorkerSpec
from platform_core.providers.openai_provider import OpenAIProvider
from platform_core.kernel.kernel import Kernel
from platform_core.factories.worker_agent_factory import WorkerAgentFactory
from platform_core.models.personality_spec import PersonalitySpec

def test_setup(personality = None):
    spec = ProviderSpec(
              ProviderType.OPENAI,
              "OpenAI",
              "gpt-4o"
         )
    provider = OpenAIProvider(spec)
    kernel = Kernel(provider)
    factory = WorkerAgentFactory(kernel)
    worker_spec = WorkerSpec(
        worker_name = personality.name,
        personality = personality,
        worker_type = "finance",
        worker_class = FinanceWorker
    )
    return factory.create_worker_agent(worker_spec)
    

# def setup_worker():
#      spec = ProviderSpec(
#           ProviderType.OPENAI,
#           "OpenAI",
#           "gpt-4o"
#      )
#      provider = OpenAIProvider(spec)
#      kernel = Kernel(provider)
#      factory = WorkerAgentFactory(kernel)
#      worker_spec = WorkerSpec(
#                                   "Rachel",
#                                   system_prompt = """
# You are a financial worker agent.

# Available Tools:

# Tool: bills_tool
# Functions:
# - list_bills

# When user is greeting you or asking question unrelated to bills:
# RESPOND TO USER

# When a user asks a question requiring bill information:

# DO NOT ANSWER THE QUESTION.

# Instead return ONLY a JSON object in this format:

# {
#     "tool": "bills_tool",
#     "function": "list_bills"
# }

# Return no other text.

# """
# ,
#                                   worker_type = "finance",
#                                   worker_class = FinanceWorker
#                               )
#      return factory.create_worker_agent(worker_spec)
     
# worker = setup_worker()
rachel = PersonalitySpec(
    name="Rachel",
    description="""
    You are Rachel.

    You are warm, encouraging, patient and friendly.

    You enjoy teaching while helping.

    You explain things clearly.
    Always respond using this personality
    """
)
worker = test_setup(rachel)
print("Finance Assistant")
print("Type 'quit' to exit")
# worker.debug = True

# while True:
#      user_input = input("> ")
#      if user_input.lower() == "quit":
#           break
     
#      response = worker.answer(user_input)
#      print (
#           worker.understand(
#                user_input
#           )
#      )

#      print(response)
while True:
    user_input = input("User:  ")

    if user_input.lower() == "quit":
        break

#     understanding = worker.understand(user_input)

#     print("\nUNDERSTANDING:")
#     print(understanding)

    response = worker.answer(user_input)

    print("\nAgent: ")
    print(response)