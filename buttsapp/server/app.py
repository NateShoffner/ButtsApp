import argparse
import asyncio
from typing import Set, Tuple

from buttsapp.common.morse import to_morse


class MorseServer:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.receivers: Set[asyncio.StreamWriter] = set()
        self.clients: Set[Tuple[asyncio.StreamReader, asyncio.StreamWriter]] = set()

    async def handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ):
        self.clients.add((reader, writer))
        try:
            role_line = await reader.readline()
            if not role_line:
                return
            role = role_line.decode(errors="ignore").strip().upper()
            if role not in ("SENDER", "RECEIVER"):
                writer.write(b"ERR expected 'SENDER' or 'RECEIVER' as first line\n")
                await writer.drain()
                return

            if role == "RECEIVER":
                self.receivers.add(writer)
                writer.write(b"OK RECEIVER\n")
                await writer.drain()
                await reader.read()  # keep open until client closes
                return

            # SENDER
            writer.write(b"OK SENDER\n")
            await writer.drain()
            while True:
                line = await reader.readline()
                if not line:
                    break
                msg = line.decode("utf-8", errors="ignore").rstrip("\r\n")
                if not msg:
                    continue
                morse = to_morse(msg) + "\n"
                dead = []
                for rcv in list(self.receivers):
                    try:
                        rcv.write(morse.encode("utf-8"))
                        await rcv.drain()
                    except Exception:
                        dead.append(rcv)
                for r in dead:
                    try:
                        r.close()
                    except Exception:
                        pass
                    self.receivers.discard(r)
        finally:
            if writer in self.receivers:
                self.receivers.discard(writer)
            self.clients.discard((reader, writer))
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    async def run(self):
        server = await asyncio.start_server(self.handle_client, self.host, self.port)
        addr = server.sockets[0].getsockname()
        print(f"[server] Listening on {addr}")
        async with server:
            await server.serve_forever()


def cli():
    parser = argparse.ArgumentParser(description="Morse server")
    parser.add_argument(
        "--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", type=int, default=8765, help="Bind port (default: 8765)"
    )
    args = parser.parse_args()
    try:
        asyncio.run(MorseServer(args.host, args.port).run())
    except KeyboardInterrupt:
        print("\n[server] Shutting down.")
