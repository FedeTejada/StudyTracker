import tkinter as tk

from studytracker.core.study_controller import StudyController
from studytracker.gui.views.main_view import MainView


class App:
    def __init__(self, controller: StudyController) -> None:
        self.controller = controller

        self.root = tk.Tk()
        self.root.title("StudyTracker")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

        self.main_view = MainView(
            parent=self.root,
            on_start=self._start,
            on_pause=self._pause,
            on_resume=self._resume,
            on_reset=self._reset,
        )
        self.main_view.pack(fill="both", expand=True)

        self._update_view()

    def run(self) -> None:
        self.root.mainloop()

    def _start(self) -> None:
        self.controller.start()
        self._update_view()

    def _pause(self) -> None:
        self.controller.pause()
        self._update_view()

    def _resume(self) -> None:
        self.controller.resume()
        self._update_view()

    def _reset(self) -> None:
        self.controller.reset()
        self._update_view()

    def _update_view(self) -> None:
        self.controller.tick()

        self.main_view.set_remaining(self.controller.remaining)
        self.main_view.set_state(self.controller.state)

        self.root.after(200, self._update_view)
