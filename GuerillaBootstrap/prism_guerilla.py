# -*- coding: utf-8 -*-

try:
    import PrismInit

    PrismInit.installGuerillaCommands()
except Exception as exc:
    try:
        import traceback

        traceback.print_exc()
    except Exception:
        print("Failed to initialize Prism Guerilla integration: %s" % exc)

