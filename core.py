
from personality import SYSTEM_PROMPT
from memory import AfterlightMemory


class AfterlightCore:

    def __init__(self, provider):
        self.provider = provider
        self.conversations = {}
        self.memory = AfterlightMemory()

    async def ask(self, user_id, message):

        user_id = str(user_id)

        if user_id not in self.conversations:
            self.conversations[user_id] = []

        history = self.conversations[user_id]

        saved_memories = self.memory.get_all(user_id)

        memory_context = "\n".join(
            f"- {item[1]}" for item in saved_memories
        )

        system_prompt = SYSTEM_PROMPT

        if memory_context:
            system_prompt += (
                "\n\nPERSONAL MEMORY:\n"
                + memory_context
                + "\nUse these memories only when relevant."
            )

        history.append({
            "role": "user",
            "content": message
        })

        try:
            answer = await self.provider.generate(
                system_prompt=system_prompt,
                messages=history
            )

            history.append({
                "role": "assistant",
                "content": answer
            })

            return answer

        except Exception:
            history.pop()
            raise

    def remember(self, user_id, content):
        return self.memory.save(user_id, content)

    def recall(self, user_id):
        return self.memory.get_all(user_id)

    def forget(self, user_id):
        self.memory.forget_all(user_id)
