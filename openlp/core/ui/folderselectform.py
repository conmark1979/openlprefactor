from PySide6 import QtWidgets, QtCore
from PySide6.QtCore import Qt, QStringListModel
from PySide6.QtWidgets import QLineEdit, QListView

from openlp.core.ui.folderselectdialog import Ui_FolderSelectDialog
from pathlib import Path
from thefuzz import process


class InterceptLineEdit(QLineEdit):
    """
    This special lineedit is to intercept the down arrow keypress.
    So that another function can be called. (i.e. focus change)
    """

    on_down_key = None

    def keyPressEvent(self, event):
        """
        Capture Key press and respond accordingly.
        :param event:
        """
        if event.key() == Qt.Key_Down:
            if self.on_down_key:
                self.on_down_key()
        super().keyPressEvent(event)


class InterceptListView(QListView):
    """
    This special listview is to intercept the down arrow keypress.
    So that another function can be called. (i.e. focus change)
    """
    on_up_key = None
    on_enter_key = None
    on_escape_key = None

    def keyPressEvent(self, event):
        """
        Capture Key press and respond accordingly.
        :param event:
        """
        if event.key() == Qt.Key_Up:
            self.on_up_key() if self.on_up_key else None
        elif event.key() == Qt.Key_Return:
            self.on_enter_key() if self.on_enter_key else None
        elif event.key() == Qt.Key_Escape:
            self.on_escape_key() if self.on_escape_key else None
        super().keyPressEvent(event)


class FolderSelectForm(QtWidgets.QDialog, Ui_FolderSelectDialog):
    """
    Folder selection form
    """

    def __init__(self, parent):
        """
        Constructor
        """
        super(FolderSelectForm, self).__init__(parent,
                                               QtCore.Qt.WindowType.WindowSystemMenuHint |
                                               QtCore.Qt.WindowType.WindowTitleHint |
                                               QtCore.Qt.WindowType.WindowCloseButtonHint)
        self.setupUi(self)

        self.pbOK.clicked.connect(self.accept)

        def replace_widget(old_widget, new_widget_class):
            old_widget.close()
            new_widget = new_widget_class(self)
            layout = old_widget.parent().layout()
            layout.replaceWidget(old_widget, new_widget)
            return new_widget

        self.edFolderInput = replace_widget(self.edFolderInput, InterceptLineEdit)
        self.edFolderInput.on_down_key = lambda: self.listView.setFocus()

        self.listView = replace_widget(self.listView, InterceptListView)
        self.listView.on_up_key = lambda: self.edFolderInput.setFocus() \
            if self.listView.currentIndex().row() == 0 else None

        self.listView.on_enter_key = lambda: self.accept()
        self.listView.on_escape_key = lambda: self.reject()

        self.start_path = None
        self.available_folders = None

        self.list_model = QStringListModel([])
        self.listView.setModel(self.list_model)

        self.edFolderInput.textEdited.connect(self.on_text_changed)
        self.set_start_path(".")
        self.edFolderInput.setFocus()


    def set_start_path(self, path):
        self.start_path = Path(path).resolve()

        self.lbBaseFolder.setText(str(self.start_path))
        self.edFolderInput.setText("")

        self.available_folders = []
        for p in self.start_path.rglob("**/*"):
            if p.is_dir():
                rel_path = str(p.resolve().relative_to(self.start_path))
                self.available_folders.append(rel_path)
        self.on_text_changed(path)

    def on_text_changed(self, text):
        data = process.extract(text, self.available_folders, limit=100)
        self.list_model.setStringList([entry[0] for entry in data])
        self.list_model.layoutChanged.emit()

    def selected_path(self):
        return self.start_path / Path(self.listView.currentIndex().data())

    @property
    def add_to_service(self):
        return self.cbAddToService.isChecked()
