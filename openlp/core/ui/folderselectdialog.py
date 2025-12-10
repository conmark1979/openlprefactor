# -*- coding: utf-8 -*-

##########################################################################
# OpenLP - Open Source Lyrics Projection                                 #
# ---------------------------------------------------------------------- #
# Copyright (c) 2008-2024 OpenLP Developers                              #
# ---------------------------------------------------------------------- #
# This program is free software: you can redistribute it and/or modify   #
# it under the terms of the GNU General Public License as published by   #
# the Free Software Foundation, either version 3 of the License, or      #
# (at your option) any later version.                                    #
#                                                                        #
# This program is distributed in the hope that it will be useful,        #
# but WITHOUT ANY WARRANTY; without even the implied warranty of         #
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the          #
# GNU General Public License for more details.                           #
#                                                                        #
# You should have received a copy of the GNU General Public License      #
# along with this program.  If not, see <https://www.gnu.org/licenses/>. #
##########################################################################

from PySide6.QtCore import (QCoreApplication, QMetaObject, QSize)
from PySide6.QtWidgets import (QCheckBox, QHBoxLayout,
                               QLabel, QLineEdit, QListView, QPushButton,
                               QSizePolicy, QSpacerItem, QVBoxLayout)


class Ui_FolderSelectDialog(object):
    def setupUi(self, FolderSelectDialog):
        if not FolderSelectDialog.objectName():
            FolderSelectDialog.setObjectName(u"FolderSelectDialog")
        FolderSelectDialog.resize(695, 471)
        self.verticalLayout = QVBoxLayout(FolderSelectDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.lbBaseFolder = QLabel(FolderSelectDialog)
        self.lbBaseFolder.setObjectName(u"lbBaseFolder")

        self.horizontalLayout_2.addWidget(self.lbBaseFolder)

        self.pbBaseDir = QPushButton(FolderSelectDialog)
        self.pbBaseDir.setObjectName(u"pbBaseDir")
        self.pbBaseDir.setMaximumSize(QSize(70, 16777215))

        self.horizontalLayout_2.addWidget(self.pbBaseDir)

        self.verticalLayout.addLayout(self.horizontalLayout_2)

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
        self.pbBaseDir.setText(QCoreApplication.translate("FolderSelectDialog", u"Change", None))
        self.cbAddToService.setText(QCoreApplication.translate("FolderSelectDialog", u"Add to Service", None))
        self.pbOK.setText(QCoreApplication.translate("FolderSelectDialog", u"Okay", None))
    # retranslateUi
