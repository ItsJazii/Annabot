import ast
import re
import unittest
from pathlib import Path


class MemoryScopeTest(unittest.TestCase):
    def test_recall_does_not_cross_chat_boundary(self):
        source = Path(__file__).with_name("main.py").read_text()
        tree = ast.parse(source)
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "search_user_history"
        )
        namespace = {
            "re": re,
            "get_conversation_key": lambda chat_id, user_id: f"{chat_id}_{user_id}",
            "_RECALL_STOPWORDS": {
                "the", "a", "an", "is", "are", "was", "were", "do", "does",
                "did", "you", "me", "my", "your", "we", "it", "to", "of", "in",
                "on", "and", "or", "but", "that", "this", "what", "when", "where",
                "who", "why", "how", "with", "about", "for", "have", "has", "had",
                "anna", "remember", "recall", "said", "told", "tell", "mention",
                "time", "talked",
            },
            "_conversation_history": {
                "-100-group_42": [
                    {"role": "user", "content": "Anna remember the public launch date"},
                ],
                "42_42": [
                    {"role": "user", "content": "my private medical appointment is Tuesday"},
                    {"role": "assistant", "content": "I will keep your medical appointment private"},
                ],
            },
        }
        exec(compile(ast.Module([function], []), "main.py", "exec"), namespace)

        matches = namespace["search_user_history"](
            "-100-group", 42, "Anna remember my medical appointment"
        )

        self.assertEqual(matches, [])


if __name__ == "__main__":
    unittest.main()
