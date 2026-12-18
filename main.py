from finance_worker import FinanceWorker
from platform_core.models.provider_spec import ProviderSpec, ProviderType
from platform_core.models.worker_spec import WorkerSpec
from platform_core.providers.openai_provider import OpenAIProvider
from platform_core.kernel.kernel import Kernel
from platform_core.factories.worker_agent_factory import WorkerAgentFactory
from platform_core.models.personality_spec import PersonalitySpec
import sys

debug = False
if len(sys.argv) > 1:
    if sys.argv[1] == "debug":
        debug = True


def test_setup(personality=None):
    spec = ProviderSpec(ProviderType.OPENAI, "OpenAI", "gpt-4o")
    provider = OpenAIProvider(spec)
    kernel = Kernel(provider)
    factory = WorkerAgentFactory(kernel)
    worker_spec = WorkerSpec(
        worker_name=personality.name,
        personality=personality,
        worker_type="finance",
        worker_class=FinanceWorker,
    )
    return factory.create_worker_agent(worker_spec)


rachel = PersonalitySpec(
    name="Rachel",
    description="""
    You are Rachel.

    You are warm, encouraging, patient and friendly.

    You enjoy teaching while helping.

    You explain things clearly.
    Always respond using this personality
    """,
)
worker = test_setup(rachel)
print("Finance Assistant")
print("Type 'quit' to exit")
worker.debug = debug

greeting = worker.greet()
print(f"\n{rachel.name}: {greeting}")

while True:
    user_input = input("\nSteve:  ")

    if user_input.lower() == "quit":
        break

    response = worker.answer(user_input)

    print(f"\n{rachel.name}: {response}")
# print("FINAL MEMORY DATA: ", worker.memory.data)
