import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from studytracker.core.timer_state import TimerState


class MainView(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        on_start: Callable[[], None],
        on_pause: Callable[[], None],
        on_resume: Callable[[], None],
        on_reset: Callable[[], None],
    ) -> None:
        super().__init__(parent, padding=20)

        self._on_start = on_start
        self._on_pause = on_pause
        self._on_resume = on_resume
        self._on_reset = on_reset

        self._build_widgets()

    def _build_widgets(self) -> None:
        self.columnconfigure(0, weight=1)

        self.title_label = ttk.Label(
            self,
            text="StudyTracker",
            font=("Arial", 20, "bold"),
        )
        self.title_label.grid(row=0, column=0, pady=(0, 20))

        self.timer_label = ttk.Label(
            self,
            text="25:00",
            font=("Arial", 48, "bold"),
        )
        self.timer_label.grid(row=1, column=0, pady=20)

        self.state_label = ttk.Label(
            self,
            text="Ready to study",
            font=("Arial", 12),
        )
        self.state_label.grid(row=2, column=0, pady=(0, 20))

        self.controls_frame = ttk.Frame(self)
        self.controls_frame.grid(row=3, column=0)

        self.start_button = ttk.Button(
            self.controls_frame,
            text="Start",
            command=self._on_start,
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.pause_button = ttk.Button(
            self.controls_frame,
            text="Pause",
            command=self._on_pause,
            state="disabled",
        )
        self.pause_button.grid(row=0, column=1, padx=5)

        self.resume_button = ttk.Button(
            self.controls_frame,
            text="Resume",
            command=self._on_resume,
            state="disabled",
        )
        self.resume_button.grid(row=0, column=2, padx=5)

        self.reset_button = ttk.Button(
            self.controls_frame,
            text="Reset",
            command=self._on_reset,
        )
        self.reset_button.grid(row=0, column=3, padx=5)

    def set_remaining(self, seconds: float) -> None:
        total_seconds = max(0, int(seconds))
        minutes, seconds = divmod(total_seconds, 60)

        self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")

    def set_state(self, state: TimerState) -> None:
        states = {
            TimerState.IDLE: "Ready to study",
            TimerState.RUNNING: "Studying...",
            TimerState.PAUSED: "Paused",
            TimerState.FINISHED: "Session completed",
        }

        self.state_label.config(text=states[state])

        self.start_button.config(
            state="normal" if state == TimerState.IDLE else "disabled"
        )
        self.pause_button.config(
            state="normal" if state == TimerState.RUNNING else "disabled"
        )
        self.resume_button.config(
            state="normal" if state == TimerState.PAUSED else "disabled"
        )
        self.reset_button.config(
            state=(
                "normal"
                if state in (TimerState.RUNNING, TimerState.PAUSED)
                else "disabled"
            )
        )
