"""Preview, confirm and undo a Desktop tidy."""
from pathlib import Path

from PySide6.QtCore import QStandardPaths, Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QLabel, QMessageBox,
                               QTreeWidget, QTreeWidgetItem, QVBoxLayout)

from core.tidy import FOLDERS, plan, tidy, undo


def _tell(title: str, message: str, problems: list[str]) -> None:
    if problems:
        message += "\n\nLeft as they were:\n" + "\n".join(problems[:15])
        if len(problems) > 15:
            message += f"\nand {len(problems) - 15} more"
    box = QMessageBox(QMessageBox.Information, title, message)
    box.setTextFormat(Qt.PlainText)
    box.exec()


class TidyDialog(QDialog):
    def __init__(self, folder: Path, moves: list[tuple[str, str]]) -> None:
        super().__init__(None, Qt.WindowStaysOnTopHint)
        self.setWindowTitle("Tidy Desktop: preview")
        self.resize(520, 420)
        layout = QVBoxLayout(self)
        label = QLabel(f"{folder}\nUntick files to leave alone. Nothing moves until you confirm.")
        label.setTextFormat(Qt.PlainText)
        layout.addWidget(label)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["File", "Move to folder"])
        self.tree.setColumnWidth(0, 320)
        layout.addWidget(self.tree)
        for name, kind in moves:
            item = QTreeWidgetItem(self.tree, [name])
            item.setCheckState(0, Qt.Checked)
            choice = QComboBox()
            choice.addItems(FOLDERS)
            choice.setCurrentText(kind)
            self.tree.setItemWidget(item, 1, choice)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        buttons.addButton("Move ticked files", QDialogButtonBox.AcceptRole)
        buttons.button(QDialogButtonBox.Cancel).setDefault(True)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected(self) -> list[tuple[str, str]]:
        items = (self.tree.topLevelItem(i) for i in range(self.tree.topLevelItemCount()))
        return [(item.text(0), self.tree.itemWidget(item, 1).currentText())
                for item in items if item.checkState(0) == Qt.Checked]


def show_tidy() -> None:
    folder = Path(QStandardPaths.writableLocation(QStandardPaths.DesktopLocation))
    try:
        moves = plan(folder)
    except OSError as error:
        _tell("Tidy Desktop", f"I couldn't read your Desktop: {error}", [])
        return
    if not moves:
        _tell("Tidy Desktop", "There are no files to tidy.", [])
        return
    dialog = TidyDialog(folder, moves)
    if dialog.exec() == QDialog.Accepted:
        count, problems = tidy(folder, dialog.selected())
        _tell("Tidy Desktop", f"Moved {count} file(s). Use 'Undo last tidy' to reverse.", problems)


def undo_tidy() -> None:
    count, problems = undo()
    message = f"Put back {count} file(s)." if count or problems else "There is nothing to undo."
    _tell("Undo last tidy", message, problems)
