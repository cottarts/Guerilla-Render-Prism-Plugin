# -*- coding: utf-8 -*-

import os


class Prism_Guerilla_Variables(object):
    def __init__(self, core, plugin):
        self.version = "v0.1.0"
        self.pluginName = "Guerilla"
        self.pluginType = "App"
        self.appShortName = "Guerilla"
        self.appType = "3d"
        self.hasQtParent = True
        self.sceneFormats = [".gproject"]
        self.appSpecificFormats = self.sceneFormats
        self.outputFormats = [".abc", ".obj", ".fbx", "ShotCam"]
        self.appColor = [210, 154, 48]
        self.renderPasses = []
        self.platforms = ["Windows"]
        self.hasIntegration = True
        self.hasIntegrationPath = True
        self.pluginDirectory = os.path.abspath(
            os.path.dirname(os.path.dirname(__file__))
        )
