from PyQt6.QtWidgets import QApplication, QDialog, QPushButton, QMessageBox

from sensubsys.ui_raw.tageditordialog import Ui_TagEditorDialog

""" Adapted from https://www.pythonguis.com/tutorials/pyqt6-creating-dialogs-qt-designer/ """
class TagEditorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Create an instance of the GUI
        self.ui = Ui_TagEditorDialog()
        # Run the .setupUi() method to show the GUI
        self.ui.setupUi(self)

        # FUNCTIONALITY ASSIGNED HERE
        self.ui.buttonBox.accepted.connect(self.validateForm)
        self.ui.buttonBox.rejected.connect(self.reject)

    def validateForm(self):
        # Validate name length
        if len(self.ui.name_lnedit.text()) < 3:
            QMessageBox.warning(self, "Validation", "Name must be at least 3 characters.")
            return

        # Validate name contents
        if "*" in self.ui.name_lnedit.text():
            QMessageBox.warning(self, "Validation", "Name cannot contain '*'.")
            return

        # Validate value by attempting to convert it to float
        try:
            float(self.ui.value_lnedit.text())
        except ValueError:  # Invalid value input
            QMessageBox.warning(self, "Validation", "Value must be a number.")
            return

        self.accept()


if __name__ == "__main__":
    app = QApplication([])

    dlg = TagEditorDialog()
    dlg.show()  # Windows are hidden by default

    app.exec()