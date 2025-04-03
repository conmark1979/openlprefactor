from typing import Callable
import time
from threading import Thread
import threading
import mido

from openlp.plugins.midi.lib.handlers_managers.device_handler import MidiDeviceHandler
from openlp.plugins.midi.lib.handlers_managers.profile_db_manager import get_midi_configuration
from openlp.plugins.midi.lib.types_definitions.constants import midi_ch_any, openlp_midi_device, disabled_midi_device


class UnifiedMido:
    # ==================== Initialization Methods ====================
    def __init__(self, on_receive_callback_ref: Callable):
        """
        Initialize the MIDI listener with a callback for MIDI events.

        :param on_receive_callback_ref: A callback function that will be called with each MIDI event.
        """
        self.thread = None
        self._event_callback = on_receive_callback_ref
        self.transmit_callback = None

        # Device connection retry timeout (in seconds)
        self.device_not_available_timeout = 1  # wait for that many seconds before rechecking

        self.listening_is_active_flag = False  # TODO: maybe it should be "is connected flag".
        self.exit_listener_flag = False
        self.receiver_disabled_flag = False  # NOTE: this flag indicates if the device has been selected as disabled

        # MIDI configuration and mappings
        self.midi_config = None
        self.mappings = None

        # Port for the MIDI input
        self.inport = None

        # Lock to protect start/stop/restart operations
        self._lock = threading.RLock()

    def __str__(self):
        return 'UnifiedMido-MIDO'

    # ==================== Thread Handling Methods ====================
    def start(self):
        """
        Start the listener in a new thread.
        """
        with self._lock:
            self.thread = Thread(target=self.retry_to_connect_and_listen)
            self.thread.start()

    def get_single_midi_event_thread_start(self):
        """
        Start a thread to listen for a single MIDI event.
        """
        with self._lock:
            self.thread = Thread(target=self.listen_for_a_single_midi_event)
            self.thread.start()

    def stop(self):
        """
        Stop listening for MIDI messages.
        """
        with self._lock:
            print("UnifiedMido | Request received to stop the MIDI listener.")
            self.request_exit()
            self.listening_is_active_flag = False
            # Only join the thread if it's not the current thread
            if self.thread and self.thread.is_alive() and self.thread is not threading.current_thread():
                self.thread.join()

            self.disconnect_device()  # Clear the port so a new connection can be established
            print("UnifiedMido | MIDI listener stopped. End of method")

    def stop_from_inside(self):
        """
        Stop listening for MIDI messages but doesn't stop the thread. Used for MIDI mapping assignments.
        """
        with self._lock:
            print("UnifiedMido | Request received to stop the MIDI listener from INSIDE.")
            self.request_exit()
            self.listening_is_active_flag = False
            self._async_pause(0.005)
            if self.inport:
                self.inport.close()
                self.inport = None  # Clear the port after closing
            print("UnifiedMido | MIDI listener stopped from INSIDE. End of method")

    def thread_restart(self):
        """
        Restart the listener by stopping the current process and starting a new one.
        """
        if self.listening_is_active_flag:
            self.stop()  # Stop the current listening process
        self.start()  # Start a new listening process

    def request_exit(self):
        """
        Signal the listener to exit.
        """
        self.exit_listener_flag = True

    # ==================== State or Utility Handling Methods ====================

    def _async_pause(self, pause_duration=0.01):
        """
        Pause the thread execution asynchronously for a specified duration.

        :param pause_duration: Duration in seconds for each pause cycle. Default is 0.01 seconds.
        """
        # NOTE: TO AVOID 100% THREAD UTILIZATION DO AN UGLY PAUSE
        time.sleep(pause_duration)

    def is_disabled(self):
        """
        Return whether the MIDI listener is disabled.
        """
        return self.receiver_disabled_flag

    @staticmethod
    def get_input_midi_device_list() -> list:
        """
        Return a list of available MIDI input devices.
        """
        return MidiDeviceHandler.get_input_midi_devices()

    def connect_to_device(self, device: str = None) -> bool:
        """
        Establish a connection to a specified MIDI device and port.
        """
        self.unpacked_midi_configuration()
        if device is None:
            device = self.midi_config.input_midi_device

        if device == disabled_midi_device['input']:
            self.receiver_disabled_flag = True
            return False

        # Create and connect to own virtual device
        if device == openlp_midi_device['gui_label']:
            try:
                self.inport = mido.open_input(name=openlp_midi_device['name'], virtual=True)  # TODO: hardcode some more
                print("UnifiedMido | Virtual MIDI device created.")
                return True
            except Exception as e:
                print(f"UnifiedMido | Failed to create virtual MIDI device. Error: {e}")
                return False

        try:
            self.inport = mido.open_input(device)  # Assuming 'device' is the name of the MIDI input port
            self.listening_is_active_flag = True
            print(f"UnifiedMido | Listening to MIDI port: {self.inport.name}")
            return True
        except IOError as e:
            print(f"UnifiedMido | Failed to connect to {device}. Error {e}")
            return False

    def disconnect_device(self):
        """
        Disconnects the MIDI device by closing the input port.
        This method is independent of the thread's start/stop lifecycle.
        """
        if self.inport:
            print("UnifiedMido | Disconnecting the MIDI device.")
            self.inport.close()
            self.inport = None  # Clear the port for reconnection

    def retry_to_connect_and_listen(self):
        """
        Main loop that keeps trying to connect and listen for MIDI events.
        This loop will continuously attempt to reconnect if a disconnection or error occurs.
        """
        while not self.exit_listener_flag:
            # Attempt to connect until successful (or exit is requested)
            while not self.connect_to_device() and not self.exit_listener_flag and not self.is_disabled():
                print(f"UnifiedMido | Retrying to connect in {self.device_not_available_timeout} seconds...")
                time.sleep(self.device_not_available_timeout)

            if self.exit_listener_flag:
                break

            # Once connected, listen for MIDI events.
            # If listen_for_midi_events returns, it indicates a disconnection or error.
            self.listen_for_midi_events()

            # After listening, disconnect the device to prepare for a reconnection attempt.
            self.disconnect_device()
            # Optionally pause before attempting to reconnect
            time.sleep(self.device_not_available_timeout)

    # ==================== MIDI Handling Methods ====================

    def listen_for_midi_events(self):
        """
        Continuously listen for MIDI messages. If a disconnection is detected
        or an error occurs, exit the loop to trigger a reconnection attempt.
        """
        check_interval = 1
        next_check = time.monotonic() + check_interval
        try:
            while self.listening_is_active_flag and not self.exit_listener_flag:
                # Periodic connectivity checks
                current_time = time.monotonic()
                if current_time >= next_check:
                    next_check = current_time + check_interval
                    if self.midi_config.input_midi_device not in mido.get_input_names():
                        print(f"UnifiedMido | Detected Device '{self.midi_config.input_midi_device}' disconnected!")
                        break  # Exit loop to trigger reconnection

                for msg in self.inport.iter_pending():
                    self.handle_midi_event(msg)
                self._async_pause()  # Default pause between loops
        except Exception as e:
            print(f"UnifiedMido | Error: Midi Receiver error detected [{e}]")
        # Exit the method to allow the main loop to try reconnecting.

    def listen_for_a_single_midi_event(self):
        """
        Listen for a single MIDI event.
        """
        while self.listening_is_active_flag:
            for msg in self.inport.iter_pending():
                self._event_callback(msg)
                return  # Return after the message is processed
            self._async_pause(0.001)

    def handle_midi_event(self, midi_message):
        """
        Process a MIDI message and trigger the callback if a mapping is found.
        """
        # Filter messages based on the selected channel
        if ((self.midi_config.input_device_channel == midi_ch_any or
             (midi_message.channel + 1) == self.midi_config.input_device_channel)):

            # Get the MIDI data value, i.e. Note or CC or Program etc.
            midi_data_1 = self.extract_midi_data1(midi_message)
            velocity_or_value = self.extract_midi_data2(midi_message)

            # Check for event matches
            matching_events = []
            for event_key, event in self.mappings.items():
                if event.midi_type == midi_message.type and event.midi_data == midi_data_1:
                    matching_events.append(event)

            # Check and validate the matching
            if len(matching_events) == 1:
                # Found exactly one matching event
                print(f"UnifiedMido | MIDI message detected {midi_message}")
                self._event_callback(matching_events[0].mapping_key, velocity_or_value)
                # Update only if the MIDI event was recognized
                if self.midi_config.device_sync:
                    self.transmit_callback()

            if len(matching_events) > 1:
                # We should never really come here if the mapping is unique as it should be.
                raise ValueError("UnifiedMido | Multiple events found for MIDI message.")

    def unpacked_midi_configuration(self):
        """
        Unpack the MIDI configuration and mapping.
        """
        self.midi_config = get_midi_configuration()
        # Extract only the mappings
        self.mappings = {key: value for key, value in self.midi_config.__dict__.items() if key.startswith("event")}

        # UI labels need to be formatted # TODO: again the direct conversion (ugly)
        for key, value in self.mappings.items():
            self.mappings[key].midi_type = value.midi_type.lower().replace(" ", "_")

        if MidiDeviceHandler.should_sanitize_names():
            self.midi_config.input_midi_device = (
                MidiDeviceHandler.match_exact_input_device_name(self.midi_config.input_midi_device))

    def extract_midi_data1(self, midi_message) -> int:
        """
        Extracts the relevant MIDI data 1 from the message (e.g. note value, control CC parameter, program number, etc.)
        """
        if hasattr(midi_message, 'note'):
            return midi_message.note
        elif hasattr(midi_message, 'control'):
            return midi_message.control
        elif hasattr(midi_message, 'program'):
            return 0  # NOTE: here we return a static value to identify the control type.
        elif hasattr(midi_message, 'pitch'):
            return 0  # NOTE: here we return a static value to identify the control type.
        else:
            raise NotImplementedError(f"UnifiedMido | MIDI conversion not implemented for {midi_message}.")

    def extract_midi_data2(self, midi_message) -> int:
        """
        Extracts the relevant MIDI data 2 (like note velocity or control CC value) from a mido message.
        """
        if hasattr(midi_message, 'velocity'):
            return midi_message.velocity
        elif hasattr(midi_message, 'value'):
            return midi_message.value
        # NOTE: The program and pitch are technically not data2.
        # However, in terms of control, here it's more useful as such!
        elif hasattr(midi_message, 'program'):
            return midi_message.program
        elif hasattr(midi_message, 'pitch'):
            return midi_message.pitch
        else:
            print(f"UnifiedMido | MIDI conversion not implemented or supported for {midi_message}.")
            return 0  # Default value for messages without a 'data2' equivalent


if __name__ == "__main__":
    # Example usage:
    def sample_callback(mapping_key, value):
        print(f"Received mapping {mapping_key} with value {value}")

    listener = UnifiedMido(sample_callback)
    listener.start()
