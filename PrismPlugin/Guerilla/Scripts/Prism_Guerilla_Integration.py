# -*- coding: utf-8 -*-

import os
import platform
import shutil
import sys

from qtpy.QtCore import *
from qtpy.QtGui import *
from qtpy.QtWidgets import *

from PrismUtils.Decorators import err_catcher_plugin as err_catcher


class Prism_Guerilla_Integration(object):
    def __init__(self, core, plugin):
        self.core = core
        self.plugin = plugin

        if platform.system() == "Windows":
            self.examplePath = r"C:\Program Files\Guerilla Render"
        else:
            self.examplePath = ""

    @err_catcher(name=__name__)
    def getExecutable(self):
        execPath = ""
        if platform.system() == "Windows":
            override = self.core.getConfig(
                "dccoverrides", "Guerilla_path", config="user"
            )
            candidates = [
                override,
                os.path.join(self.getGuerillaPath(), "guerilla.exe"),
            ]
            for path in candidates:
                if path and os.path.exists(path):
                    execPath = path
                    break

        return execPath

    @err_catcher(name=__name__)
    def getGuerillaPath(self):
        exe = r"C:\Program Files\Guerilla Render\guerilla.exe"
        if os.path.exists(exe):
            return os.path.dirname(exe)

        return ""

    def _copy_template(self, source, target, replacements):
        with open(source, "r") as src:
            data = src.read()

        for key, value in replacements.items():
            data = data.replace(key, value)

        with open(target, "w") as dst:
            dst.write(data)

    def addIntegration(self, installPath):
        try:
            integrationBase = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "Integration"
            )
            pluginsDir = os.path.join(installPath, "plugins")
            pythonDir = os.path.join(installPath, "python")

            if not os.path.exists(pluginsDir):
                os.makedirs(pluginsDir)
            if not os.path.exists(pythonDir):
                os.makedirs(pythonDir)

            replacements = {
                "PRISMROOT": repr(self.core.prismRoot.replace("\\", "/")),
                "PRISMGUERILLAPLUGIN": repr(self.plugin.pluginDirectory.replace("\\", "/")),
            }

            bootstrapSrc = os.path.join(integrationBase, "prism_guerilla.py")
            bootstrapDst = os.path.join(pluginsDir, "prism_guerilla.py")
            self._copy_template(bootstrapSrc, bootstrapDst, replacements)

            initSrc = os.path.join(integrationBase, "PrismInit.py")
            initDst = os.path.join(pythonDir, "PrismInit.py")
            self._copy_template(initSrc, initDst, replacements)

            return True

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            msgStr = (
                "Errors occurred during the installation of the Guerilla integration.\n"
                "The installation is possibly incomplete.\n\n%s\n%s\n%s"
                % (str(e), exc_type, exc_tb.tb_lineno)
            )
            msgStr += "\n\nRunning Prism as administrator could solve this problem."
            QMessageBox.warning(self.core.messageParent, "Prism Integration", msgStr)
            return False

    def removeIntegration(self, installPath):
        try:
            paths = [
                os.path.join(installPath, "plugins", "prism_guerilla.py"),
                os.path.join(installPath, "plugins", "prism_guerilla.pyc"),
                os.path.join(installPath, "python", "PrismInit.py"),
                os.path.join(installPath, "python", "PrismInit.pyc"),
            ]

            for path in paths:
                if os.path.exists(path):
                    os.remove(path)

            return True

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            msgStr = (
                "Errors occurred during the removal of the Guerilla integration.\n\n%s\n%s\n%s"
                % (str(e), exc_type, exc_tb.tb_lineno)
            )
            msgStr += "\n\nRunning Prism as administrator could solve this problem."
            QMessageBox.warning(self.core.messageParent, "Prism Integration", msgStr)
            return False

    def updateInstallerUI(self, userFolders, pItem):
        try:
            pluginItem = QTreeWidgetItem([self.plugin.pluginName])
            pItem.addChild(pluginItem)

            pluginPath = self.examplePath
            if pluginPath and os.path.exists(pluginPath):
                pluginItem.setCheckState(0, Qt.Checked)
                pluginItem.setText(1, pluginPath)
                pluginItem.setToolTip(0, pluginPath)
            else:
                pluginItem.setCheckState(0, Qt.Unchecked)
                pluginItem.setText(1, "< doubleclick to browse path >")

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            QMessageBox.warning(
                self.core.messageParent,
                "Prism Installation",
                "Errors occurred during the installation.\n"
                "The installation is possibly incomplete.\n\n%s\n%s\n%s\n%s"
                % (__file__, str(e), exc_type, exc_tb.tb_lineno),
            )
            return False

    def installerExecute(self, pluginItem, result):
        try:
            pluginPaths = []
            installLocs = []

            if pluginItem.checkState(0) != Qt.Checked:
                return installLocs

            for i in range(pluginItem.childCount()):
                item = pluginItem.child(i)
                if item.checkState(0) == Qt.Checked and os.path.exists(item.text(1)):
                    pluginPaths.append(item.text(1))

            for path in pluginPaths:
                key = "Guerilla integration"
                result[key] = self.core.integration.addIntegration(
                    self.plugin.pluginName, path=path, quiet=True
                )
                if result[key]:
                    installLocs.append(path)

            return installLocs

        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            QMessageBox.warning(
                self.core.messageParent,
                "Prism Installation",
                "Errors occurred during the installation.\n"
                "The installation is possibly incomplete.\n\n%s\n%s\n%s\n%s"
                % (__file__, str(e), exc_type, exc_tb.tb_lineno),
            )
            return False
