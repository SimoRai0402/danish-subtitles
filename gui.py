#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Drag-and-drop GUI for generating English subtitles from Danish videos.

Run with:  python gui.py
"""

import sys
import subprocess
from pathlib import Path
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout,
                               QProgressBar, QPushButton, QHBoxLayout, QMessageBox)
from pipeline import process_video

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi"}


class Worker(QThread):
    """Runs the subtitle pipeline in a background thread."""
    status = Signal(str)     # status messages
    done = Signal(object)    # path of the .srt file when finished
    failed = Signal(str)     # error message

    def __init__(self, video_path: Path):
        super().__init__()
        self.video_path = video_path

    def run(self):
        """Runs in the background thread. Never touch widgets here."""
        try:
            srt_path = process_video(self.video_path, on_status=self.status.emit)
            self.done.emit(srt_path)
        except Exception as e:
            self.failed.emit(str(e))


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Danish → English Subtitles")
        self.resize(500, 300)
        self.setAcceptDrops(True)
        self.worker = None   # no processing running yet

        self.label = QLabel("Drop a video here")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)   # range 0-0 = indeterminate (busy) progress bar
        self.progress.hide()           # hidden until processing starts
        layout.addWidget(self.progress)

        self.vlc_button = QPushButton("Watch in VLC")
        self.finder_button = QPushButton("Show in Finder")
        self.vlc_button.clicked.connect(self.open_in_vlc)
        self.finder_button.clicked.connect(self.show_in_finder)
        self.vlc_button.setEnabled(False)
        self.finder_button.setEnabled(False)

        buttons = QHBoxLayout()
        buttons.addWidget(self.vlc_button)
        buttons.addWidget(self.finder_button)
        layout.addLayout(buttons)

    def dragEnterEvent(self, event):
        """Called when a file is dragged into the window."""
        mime = event.mimeData()
        if mime.hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        """Called when the user drops the file."""
        url = event.mimeData().urls()[0]  # take the first dropped file
        file_path = Path(url.toLocalFile())
        event.acceptProposedAction()
        # Handle the file right after the drop has finished, so a dialog
        # doesn't block the Finder while the drag is still in progress
        QTimer.singleShot(0, lambda: self.handle_video(file_path))

    def handle_video(self, file_path: Path):
        """Check the dropped file and start processing if it's a video."""
        if file_path.suffix.lower() not in VIDEO_EXTENSIONS:
            self.label.setText("This file is not a video")
            return

        srt_path = file_path.with_suffix(".srt")
        if srt_path.exists():
            answer = QMessageBox.question(
                self, "Subtitles already exist",
                f"{srt_path.name} already exists next to the video.\n"
                "Do you want to overwrite it?")
            if answer != QMessageBox.StandardButton.Yes:
                self.label.setText("Cancelled: the existing subtitles were kept")
                return

        self.label.setText(f"Loaded: {file_path.name}")
        self.start_processing(file_path)

    def start_processing(self, video_path: Path):
        self.worker = Worker(video_path)
        self.worker.status.connect(self.label.setText)
        self.worker.done.connect(self.on_done)
        self.worker.failed.connect(self.on_failed)

        self.progress.show()
        self.setAcceptDrops(False)          # no second video while processing
        self.vlc_button.setEnabled(False)   # buttons disabled while processing
        self.finder_button.setEnabled(False)
        self.worker.start()

    def on_done(self, srt_path):
        self.srt_path = srt_path
        self.video_path = self.worker.video_path
        self.progress.hide()
        self.setAcceptDrops(True)
        self.label.setText(f"Done: {srt_path.name}")
        self.vlc_button.setEnabled(True)
        self.finder_button.setEnabled(True)

    def on_failed(self, message):
        self.progress.hide()
        self.setAcceptDrops(True)
        self.label.setText(f"Error: {message}")

    def open_in_vlc(self):
        try:
            subprocess.run(["open", "-a", "VLC", str(self.video_path)], check=True)
        except subprocess.CalledProcessError:
            self.label.setText("VLC not found: install it from videolan.org")

    def show_in_finder(self):
        subprocess.run(["open", "-R", str(self.srt_path)])

    def closeEvent(self, event):
        """Called when the user tries to close the window."""
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.warning(
                self, "Processing in progress",
                "Please wait until the subtitles are ready before closing the app.")
            event.ignore()   # keep the window open
        else:
            event.accept()


if __name__ == "__main__":
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()