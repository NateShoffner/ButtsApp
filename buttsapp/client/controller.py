import asyncio
import logging
import sys

from buttplug import Client, ProtocolSpec, WebsocketConnector


class ButtplugToyController:
    def __init__(self, server_url="ws://127.0.0.1:12345", logger=None):
        self.server_url = server_url
        self.client = Client("ButtplugToyController", ProtocolSpec.v3)
        self.logger = logger or self.client.logger
        self.connector = WebsocketConnector(self.server_url, logger=self.logger)

    async def connect(self):
        try:
            await self.client.connect(self.connector)
            self.logger.info("Connected to server.")
        except Exception as e:
            self.logger.error(f"Could not connect to server: {e}")
            raise

    async def scan_devices(self):
        await self.client.start_scanning()
        await self.client.stop_scanning()
        self.logger.info(f"Devices: {self.client.devices}")
        return self.client.devices

    def list_devices(self):
        devices = self.client.devices
        for k, v in devices.items():
            self.logger.info(f"Device {k}: {v}")
            self.logger.info(f"Device {k} Actuators: {v.actuators}")
            self.logger.info(f"Device {k} Linear Actuators: {v.linear_actuators}")
            self.logger.info(f"Device {k} Rotatory Actuators: {v.rotatory_actuators}")
            self.logger.info(f"Device {k} Sensors: {v.sensors}")
            for i, actuator in enumerate(v.actuators):
                self.logger.info(f"Actuator {i}: {actuator}")

    async def vibrate(self, power=0.5, duration=5):
        devices = list(self.client.devices.values())
        if not devices:
            self.logger.warning("No devices found.")
            return
        device = devices[0]
        if not device.actuators:
            self.logger.warning("No actuators found on device.")
            return
        actuator = device.actuators[0]
        self.logger.info(f"Using actuator: {actuator}")
        print(actuator.description)
        await actuator.command(power)
        await asyncio.sleep(duration)

    async def disconnect(self):
        await self.client.disconnect()
        self.logger.info("Disconnected from server.")

    async def play_morse(self, morse_code, power=0.5, wpm=20):
        """
        Play a Morse code string using vibration patterns.
        :param morse_code: Morse code string (e.g., "... --- ...")
        :param power: Vibration power (0.0 - 1.0)
        :param wpm: Morse code speed in words per minute
        """
        unit = 1.2 / wpm  # standard Morse timing
        devices = list(self.client.devices.values())
        if not devices or not devices[0].actuators:
            self.logger.warning("No device or actuator found for Morse playback.")
            return
        actuator = devices[0].actuators[0]

        for word in morse_code.strip().split("   "):  # 3 spaces between words
            for letter in word.split(" "):  # 1 space between letters
                for symbol in letter:
                    if symbol == ".":
                        await actuator.command(power)
                        await asyncio.sleep(unit)  # dit
                        await actuator.command(0)
                        await asyncio.sleep(unit)  # gap between symbols
                    elif symbol == "-":
                        await actuator.command(power)
                        await asyncio.sleep(unit * 3)  # dah
                        await actuator.command(0)
                        await asyncio.sleep(unit)  # gap between symbols
                await asyncio.sleep(
                    unit * 2
                )  # gap between letters (3 units total, 1 already waited)
            await asyncio.sleep(
                unit * 4
            )  # gap between words (7 units total, 3 already waited)
