# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'folderselectdialog.ui'
##
## Created by: Qt User Interface Compiler version 6.8.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDialog, QLineEdit, QListView,
    QSizePolicy, QVBoxLayout, QWidget)

class Ui_FolderSelectDialog(object):
    def setupUi(self, FolderSelectDialog):
        if not FolderSelectDialog.objectName():
            FolderSelectDialog.setObjectName(u"FolderSelectDialog")
        FolderSelectDialog.resize(400, 300)
        self.verticalLayout = QVBoxLayout(FolderSelectDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.lineEdit = QLineEdit(FolderSelectDialog)
        self.lineEdit.setObjectName(u"lineEdit")

        self.verticalLayout.addWidget(self.lineEdit)

        self.listView = QListView(FolderSelectDialog)
        self.listView.setObjectName(u"listView")

        self.verticalLayout.addWidget(self.listView)


        self.retranslateUi(FolderSelectDialog)

        QMetaObject.connectSlotsByName(FolderSelectDialog)
    # setupUi

    def retranslateUi(self, FolderSelectDialog):
        FolderSelectDialog.setWindowTitle(QCoreApplication.translate("FolderSelectDialog", u"Select Folder", None))
    # retranslateUi

