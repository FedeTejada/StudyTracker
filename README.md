# StudyTracker

**A desktop Pomodoro timer designed to help students build consistent study habits and track their academic progress.**

StudyTracker is a Python desktop application currently under development. Its goal is to provide a focused study environment, customizable Pomodoro sessions, and a way to keep track of study time without relying on distracting websites or applications.

The project is being developed with a modular architecture, keeping the timer engine, configuration management, graphical interface, and external integrations as separate responsibilities.

## Current Status

The project is in its early development stage. The following components have been implemented:

- **Timer engine**
  - Start, pause, resume, and reset operations.
  - Explicit state management (`IDLE`, `RUNNING`, `PAUSED`, `FINISHED`).
  - Accurate time tracking using Python's monotonic clock.
  - Input validation and well-defined state transitions.
- **Configuration management**
  - Configurable study and break durations.
  - Settings persistence in a local JSON file.
  - Platform-specific configuration directory management.
- **Automated testing**
  - Unit tests for timer behavior and configuration management.
  - Deterministic timer tests using a fake clock.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.13+ | Main programming language |
| Tkinter | Planned desktop graphical interface |
| uv | Project and dependency management |
| pytest | Automated testing |
| Ruff | Code quality and linting |
| platformdirs | Cross-platform configuration paths |

## Architecture

The project follows a modular structure that separates core application logic from configuration, user interface, and integrations.

```text
src/
└── studytracker/
    ├── config/
    │   ├── settings.py
    │   └── settings_manager.py
    ├── core/
    │   ├── timer.py
    │   ├── timer_state.py
    │   └── session.py
    ├── gui/
    ├── integrations/
    └── main.py

tests/
├── config/
└── core/
```

The `core` package contains the application's main domain logic, while `config` is responsible for managing and persisting user settings. The `gui` and `integrations` packages are intended to contain the presentation layer and external service integrations.

## Getting Started

### Prerequisites

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/)

### Development Setup

Clone the repository:

```bash
git clone https://github.com/FedeTejada/StudyTracker.git
cd StudyTracker
```

Install dependencies:

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest
```

Run the linter:

```bash
uv run ruff check .
```

> The desktop application interface is not implemented yet, so the current repository is intended for development and testing of its underlying components.

## Roadmap

- [x] Implement the timer engine.
- [x] Add timer state management.
- [x] Implement user configuration management.
- [x] Persist settings locally.
- [ ] Build the desktop graphical interface.
- [ ] Implement Pomodoro session orchestration.
- [ ] Integrate study subjects and academic tracking.
- [ ] Add automatic study-session recording.
- [ ] Implement external storage integrations.
- [ ] Add productivity statistics.
- [ ] Prepare an initial application release.

## Development Approach

Development is organized around small, focused tasks using GitHub Issues and feature branches. Each component is implemented with an emphasis on separation of concerns, validation, and automated testing.

---

**StudyTracker is a work in progress.** The goal is to build a practical study tool while exploring software design, modular architecture, and testing practices in Python.
