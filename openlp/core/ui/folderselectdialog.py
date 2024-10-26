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
from PySide6.QtWidgets import (QApplication, QCheckBox, QDialog, QHBoxLayout,
    QLabel, QLineEdit, QListView, QPushButton,
    QSizePolicy, QSpacerItem, QVBoxLayout, QWidget)

class Ui_FolderSelectDialog(object):
    def setupUi(self, FolderSelectDialog):
        if not FolderSelectDialog.objectName():
            FolderSelectDialog.setObjectName(u"FolderSelectDialog")
        FolderSelectDialog.resize(400, 300)
        self.verticalLayout = QVBoxLayout(FolderSelectDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.lbBaseFolder = QLabel(FolderSelectDialog)
        self.lbBaseFolder.setObjectName(u"lbBaseFolder")

        self.verticalLayout.addWidget(self.lbBaseFolder)

        self.edFolderInput = QLineEdit(FolderSelectDialog)
        self.edFolderInput.setObjectName(u"edFolderInput")

        self.verticalLayout.addWidget(self.edFolderInput)

        self.listView = QListView(FolderSelectDialog)
        self.listView.setObjectName(u"listView")

        self.verticalLayout.addWidget(self.listView)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.cbAddToService = QCheckBox(FolderSelectDialog)
        self.cbAddToService.setObjectName(u"cbAddToService")
        self.cbAddToService.setCheckable(True)
        self.cbAddToService.setChecked(True)

        self.horizontalLayout.addWidget(self.cbAddToService)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pbOK = QPushButton(FolderSelectDialog)
        self.pbOK.setObjectName(u"pbOK")

        self.horizontalLayout.addWidget(self.pbOK)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(FolderSelectDialog)

        QMetaObject.connectSlotsByName(FolderSelectDialog)
    # setupUi

    def retranslateUi(self, FolderSelectDialog):
        FolderSelectDialog.setWindowTitle(QCoreApplication.translate("FolderSelectDialog", u"Select Folder", None))
        self.lbBaseFolder.setText(QCoreApplication.translate("FolderSelectDialog", u".", None))
        self.cbAddToService.setText(QCoreApplication.translate("FolderSelectDialog", u"Add to Service", None))
        self.pbOK.setText(QCoreApplication.translate("FolderSelectDialog", u"Okay", None))
    # retranslateUi

