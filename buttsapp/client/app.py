import argparse
import asyncio
import sys

from buttsapp.client.controller import ButtplugToyController
from buttsapp.common.morse import from_morse


async def run_sender(reader, writer, message: str | None):
    ok = await reader.readline()
    print(ok.decode().strip())
    if message is not None:
        writer.write((message.rstrip("\n") + "\n").encode("utf-8"))
        await writer.drain()
        writer.close()
        await writer.wait_closed()
        return

    print("Type messages and press Enter to send. Ctrl+C to quit.")
    try:
        loop = asyncio.get_running_loop()
        while True:
            line = await loop.run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            writer.write(line.encode("utf-8"))
            await writer.drain()
    except KeyboardInterrupt:
        pass
    finally:
        writer.close()
        await writer.wait_closed()


async def run_receiver(reader, writer):
    ok = await reader.readline()
    controller = ButtplugToyController()
    print(ok.decode().strip())
    print("Waiting for Morse… (Ctrl+C to quit)")
    try:
        while True:
            line = await reader.readline()
            if not line:
                print("Connection closed by server.")
                break
            morse = line.decode("utf-8").strip()
            converted = from_morse(morse)
            print(f"Received Morse: {morse} -> {converted}")
            try:
                await controller.connect()
                await controller.scan_devices()
                controller.list_devices()

                if morse:
                    await controller.play_morse(morse, power=0.5, wpm=20)

            finally:
                await controller.disconnect()
    except KeyboardInterrupt:
        pass
    finally:
        writer.close()
        await writer.wait_closed()


async def main(host: str, port: int, role: str, message: str | None):
    reader, writer = await asyncio.open_connection(host, port)
    writer.write((role.upper() + "\n").encode("utf-8"))
    await writer.drain()
    if role == "sender":
        await run_sender(reader, writer, message)
    else:
        await run_receiver(reader, writer)


def cli():
    parser = argparse.ArgumentParser(description="Morse client (sender or receiver)")
    parser.add_argument(
        "--host", default="127.0.0.1", help="Server host (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", type=int, default=8765, help="Server port (default: 8765)"
    )
    parser.add_argument(
        "--role", choices=["sender", "receiver"], required=True, help="Client role"
    )
    parser.add_argument(
        "--message", default=None, help="If provided in sender mode, send once and exit"
    )
    args = parser.parse_args()
    try:
        asyncio.run(main(args.host, args.port, args.role, args.message))
    except ConnectionRefusedError:
        print(f"Could not connect to {args.host}:{args.port}")
