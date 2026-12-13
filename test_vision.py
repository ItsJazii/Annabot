import ast
import asyncio
import base64
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock


class VisionPayloadTest(unittest.IsolatedAsyncioTestCase):
    async def test_provider_receives_image_bytes_not_telegram_file_url(self):
        tree = ast.parse(Path(__file__).with_name("main.py").read_text())
        functions = [
            node for node in tree.body
            if isinstance(node, ast.AsyncFunctionDef)
            and node.name in {"_fetch_photo_data", "anna_describe_image"}
        ]
        provider = Mock(return_value=SimpleNamespace(choices=[]))
        namespace = {
            "asyncio": asyncio,
            "base64": base64,
            "OPENROUTER_MODEL": "test-model",
            "openrouter_client": SimpleNamespace(chat=SimpleNamespace(
                completions=SimpleNamespace(create=provider),
            )),
        }
        exec(compile(ast.Module(functions, []), "main.py", "exec"), namespace)
        telegram_file = SimpleNamespace(
            file_path="https://telegram.invalid/private-file-url",
            download_as_bytearray=AsyncMock(return_value=bytearray(b"\xff\xd8\xff\xd9")),
        )
        get_file = AsyncMock(return_value=telegram_file)
        update = SimpleNamespace(message=SimpleNamespace(photo=[
            SimpleNamespace(file_id="small"), SimpleNamespace(file_id="large"),
        ]))
        context = SimpleNamespace(bot=SimpleNamespace(get_file=get_file))

        image_data = await namespace["_fetch_photo_data"](update, context)
        await namespace["anna_describe_image"](image_data, "caption", "prompt", [])

        get_file.assert_awaited_once_with("large")
        sent_image = provider.call_args.kwargs["messages"][-1]["content"][1]
        self.assertEqual(sent_image, {
            "type": "image_url",
            "image_url": {"url": "data:image/jpeg;base64,/9j/2Q=="},
        })
        telegram_file.download_as_bytearray.assert_awaited_once()
