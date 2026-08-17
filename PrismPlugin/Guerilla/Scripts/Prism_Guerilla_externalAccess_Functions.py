# -*- coding: utf-8 -*-

import os
import platform
import shutil

from PrismUtils.Decorators import err_catcher_plugin as err_catcher


class Prism_Guerilla_externalAccess_Functions(object):
    def __init__(self, core, plugin):
        self.core = core
        self.plugin = plugin

    @err_catcher(name=__name__)
    def getAutobackPath(self, origin):
        autobackpath = ""
        if platform.system() == "Windows":
            autobackpath = os.path.join(self.core.getWindowsDocumentsPath(), "Guerilla")

        fileStr = "Guerilla Project File ("
        for ext in self.sceneFormats:
            fileStr += "*%s " % ext

        fileStr += ")"
        return autobackpath, fileStr

    @err_catcher(name=__name__)
    def copySceneFile(self, origin, origFile, targetPath, mode="copy"):
        if mode == "move":
            shutil.move(origFile, targetPath)
        else:
            shutil.copy2(origFile, targetPath)

        return True
