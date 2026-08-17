# -*- coding: utf-8 -*-

from Prism_Guerilla_Variables import Prism_Guerilla_Variables
from Prism_Guerilla_externalAccess_Functions import (
    Prism_Guerilla_externalAccess_Functions,
)
from Prism_Guerilla_Functions import Prism_Guerilla_Functions
from Prism_Guerilla_Integration import Prism_Guerilla_Integration


class Prism_Plugin_Guerilla(
    Prism_Guerilla_Variables,
    Prism_Guerilla_externalAccess_Functions,
    Prism_Guerilla_Functions,
    Prism_Guerilla_Integration,
):
    def __init__(self, core):
        Prism_Guerilla_Variables.__init__(self, core, self)
        Prism_Guerilla_externalAccess_Functions.__init__(self, core, self)
        Prism_Guerilla_Functions.__init__(self, core, self)
        Prism_Guerilla_Integration.__init__(self, core, self)
