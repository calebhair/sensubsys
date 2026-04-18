from PyQt6.QtWidgets import QApplication, QDialog, QPushButton, QMessageBox

from sensubsys.ui_raw.producteditordialog import Ui_ProductEditorDialog
from sensubsys.modules.classes import Database, Tag
from sensubsys.modules.ui.TagManDialog import TagManipulatorDialog
from sensubsys.modules.constants import FAMILY

""" Adapted from https://www.pythonguis.com/tutorials/pyqt6-creating-dialogs-qt-designer/ """
class ProductEditorDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        # Create an instance of the GUI
        self.ui = Ui_ProductEditorDialog()
        # Run the .setupUi() method to show the GUI
        self.ui.setupUi(self)

        # FUNCTIONALITY ASSIGNED HERE
        self.ui.buttonBox.accepted.connect(self.validateForm)
        self.ui.buttonBox.rejected.connect(self.reject)

        self.ui.tag_combobox.textActivated.connect(self.addTag)
        self.ui.remove_tag_btn.clicked.connect(self.removeTag)
        self.ui.edit_tags_btn.clicked.connect(self.openTagManDlg)

        self.db = db

        self.populateTagBox()

    def getTagsAsLabels(self):
        tags = self.db.getItems(Tag, "SELECT * FROM Tags")
        tag_labels = [f"{tag.name} *{tag.id}" for tag in tags]

        return tag_labels

    def populateTagBox(self):
        """ Gets the tags from the database, resets the tag combobox, then adds the tags as labels in the id* name format"""
        tag_labels = self.getTagsAsLabels()

        # Clear combobox and add tags to it
        self.ui.tag_combobox.clear()
        self.ui.tag_combobox.addItems(tag_labels)

    def addTag(self, text):
        """ For when a tag is selected from the combobox; adds the tag label selected to the list widget and removes it
        from the combo box """
        # Add label to list
        self.ui.tag_list.addItem(text)
        # Remove label from combobox
        self.ui.tag_combobox.removeItem(self.ui.tag_combobox.findText(text))

    def removeTag(self):
        """ Removes the tag selected in the list widget, and adds it back to the combobox """
        if len(self.ui.tag_list.selectedItems()) == 0:
            return

        # Get the selected label
        tag_label_to_rm = self.ui.tag_list.selectedItems()[0].text()
        # Add label to combobox
        self.ui.tag_combobox.addItem(tag_label_to_rm)

        # Remove label from list; iterate through each item in the list
        for i in range(self.ui.tag_list.count()):
            # If the item in the list is the label to remove, remove it
            if self.ui.tag_list.item(i) is not None and self.ui.tag_list.item(i).text() == tag_label_to_rm:
                # Removes the label
                self.ui.tag_list.takeItem(i)

    def validateForm(self):
        # Validate name length
        if len(self.ui.name_lnedit.text()) < 3:
            QMessageBox.warning(self, "Validation", "Name must be at least 3 characters.")
            return

        # Validate name contents
        if "*" in self.ui.name_lnedit.text():
            QMessageBox.warning(self, "Validation", "Name cannot contain '*'.")
            return

        # Validate price
        try:
            # Validate type; error raised if not convertible
            price = float(self.ui.price_lnedit.text())

            # Validate contents
            if price < 0:
                QMessageBox.warning(self, "Validation", "Price cannot be negative.")
                return

        except ValueError:
            QMessageBox.warning(self, "Validation", "Price must be a number.")
            return

        # Validate servings type
        try:
            servings = int(self.ui.servings_lnedit.text())
        except ValueError:
            QMessageBox.warning(self, "Validation", "Servings must be an integer.")
            return

        # Validate volume type
        try:
            volume = float(self.ui.volume_lnedit.text())
        except ValueError:
            QMessageBox.warning(self, "Validation", "Volume must be a number.")
            return

        # Validate mass type
        try:
            mass = float(self.ui.mass_lnedit.text())
        except ValueError:
            QMessageBox.warning(self, "Validation", "Mass must be a number.")
            return

        # Validate contents of size attributes
        if servings <= 0 and mass <= 0 and volume <= 0:
            QMessageBox.warning(self, "Validation", "No size specified.")
            return

        # Validate stock
        try:
            # Validate type
            stock = int(self.ui.stock_lnedit.text())

            # Validate contents
            if stock < 0:
                QMessageBox.warning(self, "Validation", "Stock cannot be negative.")
                return

        except ValueError:
            QMessageBox.warning(self, "Validation", "Stock must be an integer.")
            return

        # Validates that there is a family tag assigned
        family_tag_present = False
        for i in range(self.ui.tag_list.count()):
            item = self.ui.tag_list.item(i)

            # Check if item is a valid label
            if item is not None:
                # Get the ID of the tag in question
                tag_id = item.text().split(" *")[1]

                # Use tag ID to check if it's a family tag; if so, set family_tag_present to True, and break out of loop
                if self.db.cursor.execute("SELECT type FROM Tags WHERE tag_id = ?", (tag_id,)).fetchone()[0] == FAMILY:
                    family_tag_present = True
                    break

        if not family_tag_present:
            QMessageBox.warning(self, "Validation", "No family tag assigned.")
            return

        # Validation passed; close GUI
        self.accept()

    def openTagManDlg(self):
        """ Opens the tag manipulation dialog; refreshes combobox """
        tag_man_dlg = TagManipulatorDialog(self.db)
        tag_man_dlg.exec()

        # Get all the existing possible tags as labels
        all_tag_labels = self.getTagsAsLabels()

        # Check the list widget for tag labels that may have been deleted by the dialog
        added_tag_labels = []
        indexes_to_rm = []  # To record what tag labels have been deleted and must therefore be removed from the list
        # Go through the list of added tags
        for i in range(self.ui.tag_list.count()):
            item = self.ui.tag_list.item(i)
            # Check the item is a valid label
            if item is not None:
                # If the label should not exist, if it is not in the list of existing labels (all_tag_labels), add the
                # index to the list of indexes to be removed (this way the loop is not messed with)
                if item.text() not in all_tag_labels:
                    indexes_to_rm.append(i)
                else:
                    # Otherwise, add it to the list of available tags, which exist and have been added; these
                    # will be added to the combobox
                    added_tag_labels.append(self.ui.tag_list.item(i).text())

        # Delete the erroneous indexes
        for i in indexes_to_rm:
            self.ui.tag_list.takeItem(i)

        # Add unused tags; first, clear the combobox
        self.ui.tag_combobox.clear()
        # Iterate over all the existing tags
        for tag_label in all_tag_labels:
            # If a tag is one that has not been added, add it to the combo box
            if tag_label not in added_tag_labels:
                self.ui.tag_combobox.addItem(tag_label)


if __name__ == "__main__":
    app = QApplication([])

    import sqlite3

    conn = sqlite3.connect(
        "/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
    main_db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

    dlg = ProductEditorDialog(main_db)
    dlg.show()  # Windows are hidden by default

    app.exec()